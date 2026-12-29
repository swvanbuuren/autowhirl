// What the forces of all lubricant films have in common: the pure squeeze
// velocity, the frame along it, and the chain rule for their derivatives.
// Equations and labels: docs/theory/bearings/short.md.
#pragma once

#include <array>
#include <cmath>
#include <cstddef>
#include <limits>
#include <span>

namespace autowhirl::bearings {

template <class T> using Vector = std::array<T, 2>;

// Rows and columns are x and y, or n and t in the frame of a film.
template <class T> using Matrix = std::array<std::array<T, 2>, 2>;

template <class T> struct ForceDerivatives {
  Vector<T> force{};
  Matrix<T> position{};
  Matrix<T> velocity{};
  Vector<T> speed{};
  Vector<T> kappa{};
};

namespace detail {

// The force at a pure squeeze velocity of size 1, in the frame (n, t) along it
// (eq:squeeze-frame). Its component along t is proportional to eps_t; `t` is
// that component without this factor.
template <class T> struct Impedance {
  T n{}, t{};
};

// With the partial derivatives of the force for the position and the pure
// squeeze velocity, and that for kappa.
template <class T> struct ImpedanceDerivatives {
  Impedance<T> impedance;
  Matrix<T> position{};
  Matrix<T> velocity{};
  Vector<T> kappa{};
};

// Without pure squeeze velocity the derivative of the force with respect to it
// is -(across 1 + slope eps eps^T).
template <class T> struct Damping {
  T across{}, slope{};
};

// The J-th derivative of (g(s) - its first Skip terms) / s^Skip, with
// g(s) = atan(sqrt(s)) / sqrt(s). Coefficients of 16 terms, highest power
// first.
template <int Skip, int J>
consteval std::array<double, 16> series_coefficients() {
  std::array<double, 16> result{};
  for (int power = 0; power < 16; ++power) {
    const int k = power + J + Skip;
    double value = (k % 2 == 0 ? 1.0 : -1.0) / (2 * k + 1);
    for (int factor = power + 1; factor <= power + J; ++factor)
      value *= factor;
    result[static_cast<std::size_t>(15 - power)] = value;
  }
  return result;
}

template <int Skip, int J, class T> T series(const T &s) {
  static constexpr auto coefficients = series_coefficients<Skip, J>();
  T sum = coefficients.front();
  template for (constexpr double next :
                std::span(coefficients).template subspan<1>()) sum =
      sum *s + next;
  return sum;
}

// D = 1 - eps^2, without subtracting nearly equal squares at the wall.
template <class T> T wall_distance(const Vector<T> &position) {
  using std::sqrt;
  const auto &[x, y] = position;
  const T eccentricity = sqrt(x * x + y * y);
  return (1.0 - eccentricity) * (1.0 + eccentricity);
}

// Whether to use a series in s = D / eps_n^2: the closed forms cancel there.
template <class T> bool needs_series(const T &n, const T &d) {
  return n > 0.0 && d >= 0.0 && d < 0.1 * (n * n);
}

// The pure squeeze velocity v (eq:pure-squeeze-velocity) and the frame along
// it (eq:squeeze-frame): t = S n = (-n_y, n_x).
template <class T> struct SqueezeFrame {
  T size{};
  bool at_rest{}; // v = 0, so the frame has no direction
  Vector<T> n{};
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

// The force depends on position and speed also through the pure squeeze
// velocity (eq:short-bearing-derivatives).
template <class T>
void add_chain_rule(ForceDerivatives<T> &result, const Vector<T> &position,
                    const T &speed) {
  const auto &[x, y] = position;
  // Row (a, b) of F_v gives row (b, -a) of F_v S.
  template for (constexpr std::size_t i : {0uz, 1uz}) {
    const auto &[a, b] = result.velocity[i];
    result.position[i][0] -= 0.5 * speed * b;
    result.position[i][1] += 0.5 * speed * a;
    result.speed[i] = -0.5 * (b * x - a * y);
  }
}

} // namespace detail

// A bearing with the impedance of a film. Works for an eccentricity ratio
// below 1; at 1 only if the journal moves away from the wall. The result is
// not a number beyond.
template <class Film> struct FilmBearing {
  // eq:short-bearing-force. T is double, or a dual number in the tests.
  template <class T>
  static Vector<T> force(const Vector<T> &position, const Vector<T> &velocity,
                         const T &speed, const T &kappa) {
    const auto [size, at_rest, normal] =
        detail::squeeze_frame(position, velocity, speed);
    if (at_rest)
      return {};
    const auto [n, t] = to_frame(normal, position);
    const auto w =
        Film::impedance(n, t, detail::wall_distance(position), kappa);
    return from_frame(size, normal, {w.n, t * w.t});
  }

  // The force with eq:short-bearing-derivatives.
  template <class T>
  static ForceDerivatives<T> force_derivatives(const Vector<T> &position,
                                               const Vector<T> &velocity,
                                               const T &speed, const T &kappa) {
    const auto &[x, y] = position;
    const auto [size, at_rest, normal] =
        detail::squeeze_frame(position, velocity, speed);
    const T d = detail::wall_distance(position);
    ForceDerivatives<T> result{};
    auto &[force, by_position, by_velocity, by_speed, by_kappa] = result;
    if (at_rest) {
      const auto [across, slope] = Film::damping(d, kappa);
      by_velocity = {{{-across - slope * x * x, -slope * x * y},
                      {-slope * x * y, -across - slope * y * y}}};
    } else {
      const auto [n, t] = to_frame(normal, position);
      const auto [w, w_position, w_velocity, w_kappa] =
          Film::derivatives(n, t, d, kappa);
      force = from_frame(size, normal, {w.n, t * w.t});
      by_position = matrix_from_frame(size, normal, w_position);
      by_velocity = matrix_from_frame(T{1.0}, normal, w_velocity);
      by_kappa = from_frame(size, normal, w_kappa);
    }
    detail::add_chain_rule(result, position, speed);
    return result;
  }

private:
  // Q^T a, with Q = (n t).
  template <class T>
  static Vector<T> to_frame(const Vector<T> &normal, const Vector<T> &a) {
    const auto &[nx, ny] = normal;
    return {a[0] * nx + a[1] * ny, a[1] * nx - a[0] * ny};
  }

  // factor Q a
  template <class T>
  static Vector<T> from_frame(const T &factor, const Vector<T> &normal,
                              const Vector<T> &a) {
    const auto &[nx, ny] = normal;
    return {factor * (a[0] * nx - a[1] * ny), factor * (a[0] * ny + a[1] * nx)};
  }

  // factor Q M Q^T
  template <class T>
  static Matrix<T> matrix_from_frame(const T &factor, const Vector<T> &normal,
                                     const Matrix<T> &m) {
    const auto &[nx, ny] = normal;
    const auto &[nn, nt] = m[0];
    const auto &[tn, tt] = m[1];
    const T xx = nx * nx;
    const T xy = nx * ny;
    const T yy = ny * ny;
    const T difference = (nn - tt) * xy;
    const T sum = (nt + tn) * xy;
    return {{{factor * (nn * xx - sum + tt * yy),
              factor * (difference + nt * xx - tn * yy)},
             {factor * (difference + tn * xx - nt * yy),
              factor * (nn * yy + sum + tt * xx)}}};
  }
};

} // namespace autowhirl::bearings
