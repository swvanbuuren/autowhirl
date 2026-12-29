// Force of the long (Sommerfeld) bearing with the Guembel condition, and its
// derivatives. Equations and labels: docs/theory/bearings/long.md.
#pragma once

#include <cmath>
#include <numbers>

#include <autowhirl/bearings/film.hpp>

namespace autowhirl::bearings {

// The slenderness kappa has no influence.
struct LongFilm {
  // eq:hybrid-bearing-long-components
  template <class T>
  static detail::Impedance<T> impedance(const T &n, const T &t, const T &d,
                                        const T &) {
    const auto frame = modified_frame(n, t, d);
    const auto h = integrals<false>(frame.n, frame.t, d);
    return impedance(n, t, frame, h.nn, h.nt);
  }

  // eq:long-bearing-partials, in the frame along v
  template <class T>
  static detail::ImpedanceDerivatives<T> derivatives(const T &n, const T &t,
                                                     const T &d, const T &) {
    const auto frame = modified_frame(n, t, d);
    const auto &[scale, turn_n, turn_t, size, along, across] = frame;
    const auto h = integrals<true>(along, across, d);
    // eq:long-bearing-frame-partials
    const auto f_w = turned(-3.0, frame, h.nn, across * h.nt, h.tt);
    const auto f_e = turned(3.0 * size, frame, h.nnn, h.nnt, h.ntt);
    // The derivatives of w for position and v, with v = (-1, 0) and
    // w = -size (turn_n, turn_t).
    const T wn = 2.0 * size * turn_n;
    const T wt = 2.0 * size * turn_t;
    const Matrix<T> w_position{{{scale * (-2.0 * n + wn * n), scale * wn * t},
                                {scale * (wt * n - t), scale * (wt * t - n)}}};
    const T cross = scale * n * t;
    const Matrix<T> w_velocity{
        {{scale * (2.0 + n * n), cross}, {cross, scale * (2.0 + t * t)}}};
    detail::ImpedanceDerivatives<T> result{};
    result.impedance = impedance(n, t, frame, h.nn, h.nt);
    template for (constexpr std::size_t i : {0uz, 1uz}) {
      template for (constexpr std::size_t j : {0uz, 1uz}) {
        result.position[i][j] = f_e[i][j] + f_w[i][0] * w_position[0][j] +
                                f_w[i][1] * w_position[1][j];
        result.velocity[i][j] =
            f_w[i][0] * w_velocity[0][j] + f_w[i][1] * w_velocity[1][j];
      }
    }
    return result;
  }

  // eq:long-bearing-zero-velocity
  template <class T> static detail::Damping<T> damping(const T &d, const T &) {
    using std::sqrt;
    const T scale = 3.0 * std::numbers::pi / ((3.0 - d) * sqrt(d));
    return {.across = 2.0 * scale, .slope = 3.0 * scale / d};
  }

private:
  // The frame along the modified velocity w (eq:long-bearing-velocity) in that
  // along v, for v of size 1.
  template <class T> struct Frame {
    T scale{};            // 1 / (2 + eps^2)
    T turn_n{}, turn_t{}; // its vector n
    T size{};             // of w
    T n{}, t{};           // components of the eccentricity in it
  };

  template <class T>
  static Frame<T> modified_frame(const T &n, const T &t, const T &d) {
    using std::sqrt;
    const T qn = 1.0 + 0.5 * n * n;
    const T qt = 0.5 * n * t;
    const T q = sqrt(qn * qn + qt * qt);
    const T inverse = 1.0 / q;
    const T scale = 1.0 / (3.0 - d);
    return {.scale = scale,
            .turn_n = qn * inverse,
            .turn_t = qt * inverse,
            .size = 2.0 * scale * q,
            .n = 0.5 * n * (3.0 - d) * inverse,
            .t = t * inverse};
  }

  template <class T>
  static detail::Impedance<T> impedance(const T &n, const T &t,
                                        const Frame<T> &frame, const T &nn,
                                        const T &nt) {
    const T factor = 6.0 * frame.scale;
    return {.n = factor *
                 ((1.0 + 0.5 * n * n) * nn - 0.5 * n * t * frame.t * nt),
            .t = factor * (0.5 * n * nn + frame.turn_n * nt)};
  }

  // factor R M R^T, with the symmetric matrix M in the frame along w.
  template <class T>
  static Matrix<T> turned(const T &factor, const Frame<T> &frame, const T &nn,
                          const T &nt, const T &tt) {
    const T xx = frame.turn_n * frame.turn_n;
    const T xy = frame.turn_n * frame.turn_t;
    const T yy = frame.turn_t * frame.turn_t;
    const T cross = factor * ((nn - tt) * xy + nt * (xx - yy));
    return {{{factor * (nn * xx - 2.0 * nt * xy + tt * yy), cross},
             {cross, factor * (nn * yy + 2.0 * nt * xy + tt * xx)}}};
  }

  // Derivatives of the function H (eq:long-bearing-function), as those of I
  // for the short bearing: nt is without its factor eps_t.
  template <class T> struct Integrals {
    T nn{}, nt{};
    T tt{}, nnn{}, nnt{}, ntt{};
  };

  template <bool ThirdOrder, class T>
  static Integrals<T> integrals(const T &n, const T &t, const T &d) {
    if (detail::needs_series(n, d))
      return integrals_from_series<ThirdOrder>(n, t, d / (n * n));
    return integrals_in_closed_form<ThirdOrder>(n, t, d);
  }

  // eq:long-bearing-series, for eps_n > 0 and small s = D / eps_n^2.
  template <bool ThirdOrder, class T>
  static Integrals<T> integrals_from_series(const T &n, const T &t,
                                            const T &s) {
    const T q = 1.0 + s;
    const T k = detail::series<1, 0>(s);
    const T c1 = 2.0 / n;
    const T c2 = c1 / n;
    Integrals<T> i{};
    i.nn = c1 * (1.0 + q * k);
    i.nt = c2 * k;
    if constexpr (ThirdOrder) {
      const T r = t / n;
      const T k1 = detail::series<1, 1>(s);
      i.tt = c1 * (1.0 + s * k - 2.0 * r * r * (k + s * k1));
      i.nnn = -c2 * (1.0 + q * (3.0 * k + 2.0 * q * k1));
      i.nnt = -2.0 * c2 * r * (k + q * k1);
      i.ntt = c2 * (k - 2.0 * r * r * k1);
    }
    return i;
  }

  // eq:long-bearing-integrals
  template <bool ThirdOrder, class T>
  static Integrals<T> integrals_in_closed_form(const T &n, const T &t,
                                               const T &d) {
    using std::atan2;
    using std::sqrt;
    const T e = 1.0 / d;
    const T root = sqrt(d);
    const T i0 = 2.0 / root * atan2(root, n);
    const T b = (1.0 - t) * (1.0 + t);
    Integrals<T> i{};
    i.nn = (b * i0 - 2.0 * n) * e;
    i.nt = (n * i0 - 2.0) * e;
    if constexpr (ThirdOrder) {
      const T n2 = n * n;
      const T t2 = t * t;
      const T e2 = e * e;
      i.tt = ((1.0 - n2) * i0 - 2.0 * n * t2 / b) * e;
      i.nnn = (3.0 * n * b * i0 - 2.0 * (2.0 + n2 - 2.0 * t2)) * e2;
      i.nnt = t * ((1.0 + 2.0 * n2 - t2) * i0 - 6.0 * n) * e2;
      i.ntt = (n * (1.0 - n2 + 2.0 * t2) * i0 -
               2.0 * (1.0 - n2 + 2.0 * n2 * t2 - t2 * t2) / b) *
              e2;
    }
    return i;
  }
};

using LongBearing = FilmBearing<LongFilm>;

} // namespace autowhirl::bearings
