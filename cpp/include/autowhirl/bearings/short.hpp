// Force of the short (Ocvirk) bearing with the Guembel condition, and its
// derivatives. Equations and labels: docs/theory/bearings/short.md.
#pragma once

#include <array>
#include <cmath>
#include <limits>
#include <numbers>
#include <span>

namespace autowhirl::bearings {

template <class T> using Vector = std::array<T, 2>;

// Rows and columns are x and y.
template <class T> using Matrix = std::array<std::array<T, 2>, 2>;

template <class T> struct ForceDerivatives {
  Vector<T> force;
  Matrix<T> position;
  Matrix<T> velocity;
  Vector<T> speed;
  Vector<T> kappa;
};

namespace detail {

// Derivatives of the function I (eq:short-bearing-function) with respect to
// eps_n and eps_t. Those of third order are needed only for derivatives of
// the force, as is tt.
template <class T> struct FilmIntegrals {
  T nn, nt;
  T tt, nnn, nnt, ntt;
};

// Coefficients of the J-th derivative of g(s) = atan(sqrt(s)) / sqrt(s),
// 16 terms, highest power first.
template <int J> consteval std::array<double, 16> series_coefficients() {
  std::array<double, 16> result{};
  for (int power = 0; power < 16; ++power) {
    const int k = power + J;
    double value = (k % 2 == 0 ? 1.0 : -1.0) / (2 * k + 1);
    for (int factor = power + 1; factor <= k; ++factor)
      value *= factor;
    result[static_cast<std::size_t>(15 - power)] = value;
  }
  return result;
}

template <int J, class T> T series(const T &s) {
  static constexpr auto coefficients = series_coefficients<J>();
  T sum = coefficients.front();
  template for (constexpr double next :
                std::span(coefficients).template subspan<1>()) sum =
      sum *s + next;
  return sum;
}

// eq:short-bearing-series, for eps_n > 0 and small s = D / eps_n^2.
template <bool ThirdOrder, class T>
FilmIntegrals<T> integrals_from_series(const T &n, const T &t, const T &s) {
  const T q = 1.0 + s;
  const T g = series<0>(s);
  const T g1 = series<1>(s);
  const T g2 = series<2>(s);
  const T inverse = 1.0 / n;
  const T r = t * inverse;
  const T c3 = 4.0 * inverse * inverse * inverse;
  const T c4 = c3 * inverse;
  FilmIntegrals<T> i{};
  i.nn = c3 * (g + q * (5.0 * g1 + 2.0 * q * g2));
  i.nt = c3 * r * (3.0 * g1 + 2.0 * q * g2);
  if constexpr (ThirdOrder) {
    const T g3 = series<3>(s);
    i.tt = -c3 * (g1 - 2.0 * r * r * g2);
    i.nnn = -c4 * (3.0 * g + q * (27.0 * g1 + q * (24.0 * g2 + 4.0 * q * g3)));
    i.nnt = -2.0 * c4 * r * (6.0 * g1 + q * (9.0 * g2 + 2.0 * q * g3));
    i.ntt = c4 *
            (3.0 * g1 + 2.0 * q * g2 - 2.0 * r * r * (5.0 * g2 + 2.0 * q * g3));
  }
  return i;
}

// eq:short-bearing-recurrence
template <bool ThirdOrder, class T>
FilmIntegrals<T> integrals_from_recurrence(const T &n, const T &t, const T &d) {
  using std::atan2;
  using std::sqrt;
  const T e = 1.0 / d;
  const T root = sqrt(d);
  const T i0 = 2.0 / root * atan2(root, n);
  const T b = (1.0 - t) * (1.0 + t);
  const T c = 2.0 * n / b;
  const T i_n = (n * i0 - 2.0) * e;
  const T i_t = t * (i0 - c) * e;
  FilmIntegrals<T> i{};
  i.nn = (i0 + 3.0 * n * i_n) * e;
  i.nt = (n * i_t + 2.0 * t * i_n) * e;
  if constexpr (ThirdOrder) {
    i.tt = (i0 - c + 3.0 * t * i_t - 2.0 * t * t * c / b) * e;
    i.nnn = (4.0 * i_n + 5.0 * n * i.nn) * e;
    i.nnt = (i_t + 3.0 * n * i.nt + 2.0 * t * i.nn) * e;
    i.ntt = (2.0 * i_n + n * i.tt + 4.0 * t * i.nt) * e;
  }
  return i;
}

// D = 1 - eps^2, without subtracting nearly equal squares at the wall.
template <class T> T wall_distance(const Vector<T> &position) {
  using std::sqrt;
  const auto &[x, y] = position;
  const T eccentricity = sqrt(x * x + y * y);
  return (1.0 - eccentricity) * (1.0 + eccentricity);
}

template <bool ThirdOrder, class T>
FilmIntegrals<T> film_integrals(const T &n, const T &t, const T &d) {
  const T n2 = n * n;
  if (n > 0.0 && d >= 0.0 && d < 0.1 * n2)
    return integrals_from_series<ThirdOrder>(n, t, d / n2);
  return integrals_from_recurrence<ThirdOrder>(n, t, d);
}

// The pure squeeze velocity v (eq:pure-squeeze-velocity) and the frame along
// it (eq:squeeze-frame): t = S n = (-n_y, n_x).
template <class T> struct SqueezeFrame {
  T size;
  bool at_rest; // v = 0, so the frame has no direction
  Vector<T> n;
};

template <class T>
SqueezeFrame<T> squeeze_frame(const Vector<T> &position,
                              const Vector<T> &velocity, const T &speed) {
  using std::sqrt;
  const T vx = velocity[0] + 0.5 * speed * position[1];
  const T vy = velocity[1] - 0.5 * speed * position[0];
  const T square = vx * vx + vy * vy;
  // Below this the square loses digits, and the force is zero in practice.
  if (square < std::numeric_limits<double>::min())
    return {.size = 0.0, .at_rest = true, .n = {}};
  const T size = sqrt(square);
  return {.size = size, .at_rest = false, .n = {-vx / size, -vy / size}};
}

} // namespace detail

// Works for an eccentricity ratio below 1; at 1 only if the journal moves away
// from the wall. The result is not a number beyond.
struct ShortBearing {
  // eq:short-bearing-force. T is double, or a dual number in the tests.
  template <class T>
  static Vector<T> force(const Vector<T> &position, const Vector<T> &velocity,
                         const T &speed, const T &kappa) {
    const auto [size, at_rest, normal] =
        detail::squeeze_frame(position, velocity, speed);
    if (at_rest)
      return {};
    const auto &[nx, ny] = normal;
    const T n = position[0] * nx + position[1] * ny;
    const T t = position[1] * nx - position[0] * ny;
    const auto i =
        detail::film_integrals<false>(n, t, detail::wall_distance(position));
    const T scale = size / (4.0 * kappa * kappa);
    return {scale * (i.nn * nx - i.nt * ny), scale * (i.nn * ny + i.nt * nx)};
  }

  // The force with eq:short-bearing-derivatives, or
  // eq:short-bearing-zero-velocity without squeeze velocity.
  template <class T>
  static ForceDerivatives<T> force_derivatives(const Vector<T> &position,
                                               const Vector<T> &velocity,
                                               const T &speed, const T &kappa) {
    using std::sqrt;
    const auto &[x, y] = position;
    const auto [size, at_rest, normal] =
        detail::squeeze_frame(position, velocity, speed);
    const T d = detail::wall_distance(position);
    const T scale = 1.0 / (4.0 * kappa * kappa);
    ForceDerivatives<T> result{};
    auto &[force, by_position, by_velocity, by_speed, by_kappa] = result;
    if (at_rest) {
      const T factor = -std::numbers::pi * scale / (d * sqrt(d));
      by_velocity = {
          {{factor * (1.0 + 3.0 / d * x * x), factor * 3.0 / d * x * y},
           {factor * 3.0 / d * x * y, factor * (1.0 + 3.0 / d * y * y)}}};
    } else {
      const auto &[nx, ny] = normal;
      const auto i =
          detail::film_integrals<true>(x * nx + y * ny, y * nx - x * ny, d);
      const T f = scale * size;
      force = {f * (i.nn * nx - i.nt * ny), f * (i.nn * ny + i.nt * nx)};
      // eq:short-bearing-partials
      by_velocity = from_frame(-scale, normal, i.nn, i.nt, i.tt);
      by_position = from_frame(f, normal, i.nnn, i.nnt, i.ntt);
      by_kappa = {-2.0 / kappa * force[0], -2.0 / kappa * force[1]};
    }
    add_speed_terms(by_position, by_velocity, by_speed, position, speed);
    return result;
  }

private:
  // factor Q M Q^T, with the symmetric matrix M in the frame (n, t).
  template <class T>
  static Matrix<T> from_frame(const T &factor, const Vector<T> &normal,
                              const T &nn, const T &nt, const T &tt) {
    const auto &[nx, ny] = normal;
    const T xx = nx * nx;
    const T xy = nx * ny;
    const T yy = ny * ny;
    const T cross = factor * ((nn - tt) * xy + nt * (xx - yy));
    return {{{factor * (nn * xx - 2.0 * nt * xy + tt * yy), cross},
             {cross, factor * (nn * yy + 2.0 * nt * xy + tt * xx)}}};
  }

  // The chain rule for the pure squeeze velocity, which depends on position
  // and speed. Row (a, b) of F_v gives row (b, -a) of F_v S.
  template <class T>
  static void add_speed_terms(Matrix<T> &by_position,
                              const Matrix<T> &by_velocity, Vector<T> &by_speed,
                              const Vector<T> &position, const T &speed) {
    template for (constexpr std::size_t i : {0uz, 1uz}) {
      const auto &[a, b] = by_velocity[i];
      by_position[i][0] -= 0.5 * speed * b;
      by_position[i][1] += 0.5 * speed * a;
      by_speed[i] = -0.5 * (b * position[0] - a * position[1]);
    }
  }
};

} // namespace autowhirl::bearings
