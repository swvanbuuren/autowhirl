// Force of the short (Ocvirk) bearing with the Guembel condition, and its
// derivatives. Equations and labels: docs/theory/bearings/short.md.
#pragma once

#include <cmath>
#include <numbers>

#include <autowhirl/bearings/film.hpp>

namespace autowhirl::bearings {

struct ShortFilm {
  // eq:short-bearing-force
  template <class T>
  static detail::Impedance<T> impedance(const T &n, const T &t, const T &d,
                                        const T &kappa) {
    const auto i = integrals<false>(n, t, d);
    const T scale = 1.0 / (4.0 * kappa * kappa);
    return {.n = scale * i.nn, .t = scale * i.nt};
  }

  // eq:short-bearing-partials
  template <class T>
  static detail::ImpedanceDerivatives<T>
  derivatives(const T &n, const T &t, const T &d, const T &kappa) {
    const auto i = integrals<true>(n, t, d);
    const T scale = 1.0 / (4.0 * kappa * kappa);
    const T nt = scale * t * i.nt;
    const T nnt = scale * i.nnt;
    const T by_kappa = -2.0 / kappa * scale;
    return {.impedance = {.n = scale * i.nn, .t = scale * i.nt},
            .position = {{{scale * i.nnn, nnt}, {nnt, scale * i.ntt}}},
            .velocity = {{{-scale * i.nn, -nt}, {-nt, -scale * i.tt}}},
            .kappa = {by_kappa * i.nn, by_kappa * t * i.nt}};
  }

  // eq:short-bearing-zero-velocity
  template <class T>
  static detail::Damping<T> damping(const T &d, const T &kappa) {
    using std::sqrt;
    const T across = std::numbers::pi / (4.0 * kappa * kappa * d * sqrt(d));
    return {.across = across, .slope = 3.0 * across / d};
  }

private:
  // Derivatives of the function I (eq:short-bearing-function) with respect to
  // eps_n and eps_t, that for both without its factor eps_t. Those of third
  // order are needed only for derivatives of the force, as is tt.
  template <class T> struct Integrals {
    T nn{}, nt{};
    T tt{}, nnn{}, nnt{}, ntt{};
  };

  template <bool ThirdOrder, class T>
  static Integrals<T> integrals(const T &n, const T &t, const T &d) {
    if (detail::needs_series(n, d))
      return integrals_from_series<ThirdOrder>(n, t, d / (n * n));
    return integrals_from_recurrence<ThirdOrder>(n, t, d);
  }

  // eq:short-bearing-series, for eps_n > 0 and small s = D / eps_n^2.
  template <bool ThirdOrder, class T>
  static Integrals<T> integrals_from_series(const T &n, const T &t,
                                            const T &s) {
    const T q = 1.0 + s;
    const T g = detail::series<0, 0>(s);
    const T g1 = detail::series<0, 1>(s);
    const T g2 = detail::series<0, 2>(s);
    const T inverse = 1.0 / n;
    const T c3 = 4.0 * inverse * inverse * inverse;
    const T c4 = c3 * inverse;
    Integrals<T> i{};
    i.nn = c3 * (g + q * (5.0 * g1 + 2.0 * q * g2));
    i.nt = c4 * (3.0 * g1 + 2.0 * q * g2);
    if constexpr (ThirdOrder) {
      const T r = t * inverse;
      const T g3 = detail::series<0, 3>(s);
      i.tt = -c3 * (g1 - 2.0 * r * r * g2);
      i.nnn =
          -c4 * (3.0 * g + q * (27.0 * g1 + q * (24.0 * g2 + 4.0 * q * g3)));
      i.nnt = -2.0 * c4 * r * (6.0 * g1 + q * (9.0 * g2 + 2.0 * q * g3));
      i.ntt = c4 * (3.0 * g1 + 2.0 * q * g2 -
                    2.0 * r * r * (5.0 * g2 + 2.0 * q * g3));
    }
    return i;
  }

  // eq:short-bearing-recurrence
  template <bool ThirdOrder, class T>
  static Integrals<T> integrals_from_recurrence(const T &n, const T &t,
                                                const T &d) {
    using std::atan2;
    using std::sqrt;
    const T e = 1.0 / d;
    const T root = sqrt(d);
    const T i0 = 2.0 / root * atan2(root, n);
    const T b = d + n * n; // with the same rounding error as D
    const T c = 2.0 * n / b;
    const T i_n = (n * i0 - 2.0) * e;
    const T i_t = (i0 - c) * e; // without the factor eps_t
    Integrals<T> i{};
    i.nn = (i0 + 3.0 * n * i_n) * e;
    i.nt = (n * i_t + 2.0 * i_n) * e;
    if constexpr (ThirdOrder) {
      const T t2 = t * t;
      i.tt = (i0 - c + t2 * (3.0 * i_t - 2.0 * c / b)) * e;
      i.nnn = (4.0 * i_n + 5.0 * n * i.nn) * e;
      i.nnt = t * (i_t + 3.0 * n * i.nt + 2.0 * i.nn) * e;
      i.ntt = (2.0 * i_n + n * i.tt + 4.0 * t2 * i.nt) * e;
    }
    return i;
  }
};

using ShortBearing = FilmBearing<ShortFilm>;

} // namespace autowhirl::bearings
