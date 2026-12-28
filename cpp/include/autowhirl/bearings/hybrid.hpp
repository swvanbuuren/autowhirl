// Force of the hybrid bearing, a combination of the short and the long one for
// a finite length, and its derivatives. Equations and labels:
// docs/theory/bearings/hybrid.md.
#pragma once

#include <autowhirl/bearings/film.hpp>
#include <autowhirl/bearings/long.hpp>
#include <autowhirl/bearings/short.hpp>

namespace autowhirl::bearings {

struct HybridFilm {
  // eq:hybrid-bearing-force and eq:hybrid-bearing-factor
  template <class T>
  static detail::Impedance<T> impedance(const T &n, const T &t, const T &d,
                                        const T &kappa) {
    const auto s = ShortFilm::impedance(n, t, d, kappa);
    const auto l = LongFilm::impedance(n, t, d, kappa);
    return {.n = s.n * (l.n / (s.n + l.n)), .t = s.t * (l.t / (s.t + l.t))};
  }

  // eq:hybrid-bearing-partials
  template <class T>
  static detail::ImpedanceDerivatives<T>
  derivatives(const T &n, const T &t, const T &d, const T &kappa) {
    const auto s = ShortFilm::derivatives(n, t, d, kappa);
    const auto l = LongFilm::derivatives(n, t, d, kappa);
    // The ratios W_i / S_i and W_i / L_i.
    const T sum_n = s.impedance.n + l.impedance.n;
    const T sum_t = s.impedance.t + l.impedance.t;
    const Vector<T> of_short{l.impedance.n / sum_n, l.impedance.t / sum_t};
    const Vector<T> of_long{s.impedance.n / sum_n, s.impedance.t / sum_t};
    const detail::Impedance<T> w{.n = s.impedance.n * of_short[0],
                                 .t = s.impedance.t * of_short[1]};
    detail::ImpedanceDerivatives<T> result{};
    result.impedance = w;
    template for (constexpr std::size_t i : {0uz, 1uz}) {
      const T by_short = of_short[i] * of_short[i];
      const T by_long = of_long[i] * of_long[i];
      template for (constexpr std::size_t j : {0uz, 1uz}) {
        result.position[i][j] =
            by_short * s.position[i][j] + by_long * l.position[i][j];
        result.velocity[i][j] =
            by_short * s.velocity[i][j] + by_long * l.velocity[i][j];
      }
      result.kappa[i] = by_short * s.kappa[i];
    }
    // The matrices T: a change of v along t turns the frame.
    const Vector<T> &a = of_short;
    const Vector<T> &b = of_long;
    result.velocity[0][1] -=
        t * (a[0] * a[0] * s.impedance.t + b[0] * b[0] * l.impedance.t - w.t);
    result.velocity[1][1] +=
        a[1] * a[1] * s.impedance.n + b[1] * b[1] * l.impedance.n - w.n;
    return result;
  }

  // eq:hybrid-bearing-damping
  template <class T>
  static detail::Damping<T> damping(const T &d, const T &kappa) {
    const auto s = ShortFilm::damping(d, kappa);
    const auto l = LongFilm::damping(d, kappa);
    const T sum = s.across + l.across;
    const T slopes = s.slope + l.slope;
    const T square = 1.0 - d; // eps^2
    return {.across = s.across * (l.across / sum),
            .slope =
                (s.across * s.across * l.slope + l.across * l.across * s.slope +
                 s.slope * l.slope * square * sum) /
                (sum * (sum + slopes * square))};
  }
};

using HybridBearing = FilmBearing<HybridFilm>;

} // namespace autowhirl::bearings
