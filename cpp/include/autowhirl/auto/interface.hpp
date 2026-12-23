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

#include <concepts>
#include <span>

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
  int uses_fortran;
};

extern const user_function_list user;

} // extern "C"

namespace autowhirl::auto07p {

// A model for AUTO: a fixed state dimension, a right-hand side and default
// start values. Jacobians are not supplied yet, so runs use JAC=0.
template <class M>
concept AutoModel =
    requires(std::span<const double> u, std::span<const double> par,
             std::span<double> f, std::span<double> u_out,
             std::span<double> par_out) {
      { M::ndim } -> std::convertible_to<int>;
      M::rhs(u, par, f);
      M::start(u_out, par_out);
    };

// AUTO passes PAR with at least NPAR entries; 36 is AUTO's built-in NPARX.
inline constexpr std::size_t npar_max = 36;

template <AutoModel M> struct Adapter {
  static int func(int ndim, const double *u, const int *, const double *par,
                  int, double *f, double *, double *) {
    M::rhs(std::span<const double>(u, ndim),
           std::span<const double>(par, npar_max), std::span<double>(f, ndim));
    return 0;
  }

  static int stpnt(int ndim, double, double *u, double *par) {
    M::start(std::span<double>(u, ndim), std::span<double>(par, npar_max));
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

  static int pvls(int, const double *, double *) { return 0; }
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
