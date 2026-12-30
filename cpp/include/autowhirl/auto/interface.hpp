// Binding between C++ models and AUTO-07p's C interface.
//
// AUTO's Fortran driver (src/user_c.f90) calls the user functions through a
// global table named `user`. A model executable defines that table with
// AUTOWHIRL_AUTO_MODEL(Model), where Model satisfies the AutoModel concept.
//
// Arrays follow AUTO's conventions: `par` is 0-based here, so AUTO's PAR(1)
// is par[0]. Parameters and start values may also be overridden from the
// constants file (keys PAR and U), which AUTO applies after stpnt.
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <concepts>
#include <cstddef>
#include <ranges>
#include <span>

#include <autowhirl/columns.hpp>

extern "C" {

using auto_func_t = int(int ndim, const double *u, const int *icp,
                        const double *par, int ijac, double *f, double *dfdu,
                        double *dfdp);
using auto_stpnt_t = int(int ndim, double t, double *u, double *par);
using auto_bcnd_t = int(int ndim, const double *par, const int *icp, int nbc,
                        const double *u0, const double *u1, int ijac,
                        double *fb, double *dbc);
using auto_icnd_t = int(int ndim, const double *par, const int *icp, int nint,
                        const double *u, const double *uold, const double *udot,
                        const double *upold, int ijac, double *fi,
                        double *dint);
using auto_fopt_t = int(int ndim, const double *u, const int *icp,
                        const double *par, int ijac, double *fs, double *dfdu,
                        double *dfdp);
using auto_pvls_t = int(int ndim, const double *u, double *par);

// Layout must match `user_function_list` in AUTO's src/user_c.f90.
struct user_function_list {
  auto_func_t *func;
  auto_stpnt_t *stpnt;
  auto_bcnd_t *bcnd;
  auto_icnd_t *icnd;
  auto_fopt_t *fopt;
  auto_pvls_t *pvls;
  int uses_fortran{};
};

extern const user_function_list user;

// AUTO's GETP: properties of the solution that pvls receives.
double getp_c(const char *code, int index, const double *u);

} // extern "C"

namespace autowhirl::auto07p {

// AUTO passes PAR with at least this many entries: its built-in NPARX.
inline constexpr std::size_t npar_max = 36;

// A model for AUTO: a fixed number of states and parameters, a right-hand
// side, its derivatives and default start values.
//
// `derivatives` calculates the right-hand side as well. It sets only the
// nonzero elements of dfdu and dfdp, which must be zero on entry.
template <class M>
concept AutoModel =
    std::same_as<decltype(M::ndim), const std::size_t> &&
    std::same_as<decltype(M::npar), const std::size_t> &&
    (M::npar <= npar_max) &&
    requires(std::span<const double, M::ndim> u,
             std::span<const double, M::npar> par,
             std::span<double, M::ndim> out, std::span<double, M::npar> par_out,
             Columns<M::ndim, M::ndim> dfdu, Columns<M::ndim, M::npar> dfdp) {
      M::template rhs<double>(u, par, out);
      M::derivatives(u, par, out, dfdu, dfdp);
      M::start(out, par_out);
    };

// A model can define measures of a state. Their maxima over the solution are
// then available as AUTO's PAR(13) and following.
inline constexpr std::size_t measure_index = 12;

template <class M>
concept Measurable =
    requires(std::span<const double, M::ndim> u,
             std::span<const double, M::npar> par) { M::measures(u, par); };

// It can also define a share: the ratio of two integrals over a periodic
// solution, available as PAR(16). It is 0 for a solution that does not move.
inline constexpr std::size_t share_index = 15;

template <class M>
concept Shared = requires(std::span<const double, M::ndim> u) {
  { M::share(u) } -> std::same_as<std::array<double, 2>>;
};

template <AutoModel M> struct Adapter {
  // View of one of AUTO's state arrays. The program stops if NDIM in the
  // constants file differs from the model's (_GLIBCXX_ASSERTIONS).
  template <class T> static std::span<T, M::ndim> state(T *data, int ndim) {
    return std::span<T, M::ndim>(data, static_cast<std::size_t>(ndim));
  }

  template <class T> static std::span<T, M::npar> parameters(T *par) {
    return std::span<T, M::npar>(par, M::npar);
  }

  // A step of AUTO's Newton method can lead to a state where the model has no
  // value, such as a journal outside the bearing. AUTO takes a result that is
  // not a number for converged. A huge rate makes it repeat the step with half
  // the size.
  static constexpr double huge = 1e50;

  template <std::size_t N>
  static void replace_not_finite(std::span<double, N> values, double by) {
    std::ranges::replace_if(
        values, [](double value) { return !std::isfinite(value); }, by);
  }

  // ijac = 0: only f. 1: also dfdu; dfdp may then be a dummy. 2: both.
  static int func(int ndim, const double *u, const int *, const double *par,
                  int ijac, double *f, double *dfdu, double *dfdp) {
    const auto rate = state(f, ndim);
    if (ijac == 0) {
      M::template rhs<double>(state(u, ndim), parameters(par), rate);
      replace_not_finite(rate, huge);
      return 0;
    }
    std::array<double, M::ndim * M::npar> unused{};
    double *const by_parameters = ijac == 1 ? unused.data() : dfdp;
    std::ranges::fill_n(dfdu, M::ndim * M::ndim, 0.0);
    std::ranges::fill_n(by_parameters, M::ndim * M::npar, 0.0);
    M::derivatives(state(u, ndim), parameters(par), rate,
                   Columns<M::ndim, M::ndim>(dfdu),
                   Columns<M::ndim, M::npar>(by_parameters));
    replace_not_finite(rate, huge);
    replace_not_finite(
        std::span<double, M::ndim * M::ndim>(dfdu, M::ndim * M::ndim), 0.0);
    replace_not_finite(
        std::span<double, M::ndim * M::npar>(by_parameters, M::ndim * M::npar),
        0.0);
    return 0;
  }

  static int stpnt(int ndim, double, double *u, double *par) {
    M::start(state(u, ndim), parameters(par));
    return 0;
  }

  static int bcnd(int, const double *, const int *, int, const double *,
                  const double *, int, double *, double *) {
    return 0;
  }

  static int icnd(int, const double *, const int *, int, const double *,
                  const double *, const double *, const double *, int, double *,
                  double *) {
    return 0;
  }

  static int fopt(int, const double *, const int *, const double *, int,
                  double *, double *, double *) {
    return 0;
  }

  // u is one state for an equilibrium, and otherwise the states at all
  // points of the mesh, as in GETP in AUTO's src/support.f90.
  static int pvls(int, const double *u, double *par) {
    if constexpr (Measurable<M>) {
      const auto get = [u](const char *code, int index = 0) {
        return static_cast<std::size_t>(getp_c(code, index, u));
      };
      const bool orbit = getp_c("DTM", 1, u) > 0.0; // length of an interval
      const std::size_t intervals = orbit ? get("NTST") : 0;
      const std::size_t steps = get("NCOL");
      const std::size_t stride = get("NDX");
      const auto point = [&](std::size_t i) {
        return std::span<const double, M::ndim>(u + i * stride, M::ndim);
      };
      const std::span<const double, M::npar> values(par, M::npar);
      auto maxima = M::measures(point(0), values);
      for (std::size_t i = 1; i <= intervals * steps; ++i)
        for (auto &&[maximum, value] :
             std::views::zip(maxima, M::measures(point(i), values)))
          maximum = std::max(maximum, value);
      std::ranges::copy(maxima, par + measure_index);

      if constexpr (Shared<M>) {
        static_assert(measure_index + maxima.size() <= share_index);
        std::array<double, 2> integral{};
        for (std::size_t i = 0; i < intervals; ++i)
          for (std::size_t j = 0; j <= steps; ++j) {
            const double weight = getp_c("DTM", static_cast<int>(i) + 1, u) *
                                  getp_c("WIN", static_cast<int>(j), u);
            const auto [part, whole] = M::share(point(i * steps + j));
            integral[0] += weight * part;
            integral[1] += weight * whole;
          }
        par[share_index] = integral[1] > 0.0 ? integral[0] / integral[1] : 0.0;
      }
    }
    return 0;
  }
};

template <AutoModel M> constexpr user_function_list make_user_function_list() {
  return {&Adapter<M>::func,
          &Adapter<M>::stpnt,
          &Adapter<M>::bcnd,
          &Adapter<M>::icnd,
          &Adapter<M>::fopt,
          &Adapter<M>::pvls,
          0};
}

} // namespace autowhirl::auto07p

// Define AUTO's function table for one model; use once per executable.
#define AUTOWHIRL_AUTO_MODEL(Model)                                            \
  const user_function_list user =                                              \
      autowhirl::auto07p::make_user_function_list<Model>()
