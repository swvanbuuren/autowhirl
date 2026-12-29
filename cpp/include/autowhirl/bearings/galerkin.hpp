// Force of a bearing of finite length by Galerkin's method, and its
// derivatives. Equations and labels: docs/theory/bearings/galerkin.md.
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <limits>
#include <numbers>
#include <ranges>

#include <autowhirl/bearings/film.hpp>
#include <autowhirl/lanes.hpp>

namespace autowhirl::bearings {

namespace detail {

// beta_m^2 and s_m^2 of the axial functions (eq:galerkin-axial).
struct AxialFunction {
  double eigenvalue{}, weight{};
};

// They are the eigenvalues of the matrix L^-1 K L^-T, with the integrals K of
// the slopes and L L^T of the functions (1/4 - z^2) z^(2 i), and the squares
// of the components of L^-1 times their integrals along the eigenvectors.
template <std::size_t M>
consteval std::array<AxialFunction, M> axial_functions() {
  using Square = std::array<std::array<long double, M>, M>;
  // Integral of z^(2 k) over the length.
  const auto moment = [](std::size_t k) {
    long double value = 1.0L;
    for (std::size_t i = 0; i < k; ++i)
      value /= 4.0L;
    return value / static_cast<long double>(2 * k + 1);
  };
  Square matrix{};
  Square mass{};
  std::array<long double, M> integral{};
  for (std::size_t i = 0; i < M; ++i) {
    integral[i] = moment(i) / 4.0L - moment(i + 1);
    for (std::size_t j = 0; j < M; ++j) {
      const std::size_t k = i + j;
      const auto a = static_cast<long double>(i);
      const auto b = static_cast<long double>(j);
      mass[i][j] = moment(k) / 16.0L - moment(k + 1) / 2.0L + moment(k + 2);
      matrix[i][j] =
          (k > 0 && a * b > 0.0L ? a * b * moment(k - 1) / 4.0L : 0.0L) -
          (a * (b + 1.0L) + b * (a + 1.0L)) * moment(k) +
          4.0L * (a + 1.0L) * (b + 1.0L) * moment(k + 1);
    }
  }
  // Multiply with L^-1 from both sides, while the mass matrix becomes 1.
  for (std::size_t i = 0; i < M; ++i) {
    const long double scale = 1.0L / std::sqrt(mass[i][i]);
    for (std::size_t j = 0; j < M; ++j) {
      mass[i][j] *= scale;
      matrix[i][j] *= scale;
    }
    for (std::size_t j = 0; j < M; ++j) {
      mass[j][i] *= scale;
      matrix[j][i] *= scale;
    }
    integral[i] *= scale;
    for (std::size_t row = i + 1; row < M; ++row) {
      const long double factor = mass[row][i];
      for (std::size_t j = 0; j < M; ++j) {
        mass[row][j] -= factor * mass[i][j];
        matrix[row][j] -= factor * matrix[i][j];
      }
      for (std::size_t j = 0; j < M; ++j) {
        mass[j][row] -= factor * mass[j][i];
        matrix[j][row] -= factor * matrix[j][i];
      }
      integral[row] -= factor * integral[i];
    }
  }
  // Jacobi's method: rotations in the plane (i, j) that make (i, j) zero.
  for (int sweep = 0; sweep < 12; ++sweep)
    for (std::size_t i = 0; i < M; ++i)
      for (std::size_t j = i + 1; j < M; ++j) {
        if (matrix[i][j] == 0.0L)
          continue;
        const long double ratio =
            (matrix[j][j] - matrix[i][i]) / (2.0L * matrix[i][j]);
        const long double tangent =
            (ratio < 0.0L ? -1.0L : 1.0L) /
            (std::abs(ratio) + std::sqrt(ratio * ratio + 1.0L));
        const long double c = 1.0L / std::sqrt(tangent * tangent + 1.0L);
        const long double s = tangent * c;
        const auto rotate = [&](long double &a, long double &b) {
          const long double old = a;
          a = c * old - s * b;
          b = s * old + c * b;
        };
        for (std::size_t k = 0; k < M; ++k)
          rotate(matrix[i][k], matrix[j][k]);
        for (std::size_t k = 0; k < M; ++k)
          rotate(matrix[k][i], matrix[k][j]);
        rotate(integral[i], integral[j]);
      }
  std::array<AxialFunction, M> result{};
  for (std::size_t i = 0; i < M; ++i)
    result[i] = {.eigenvalue = static_cast<double>(matrix[i][i]),
                 .weight = static_cast<double>(integral[i] * integral[i])};
  return result;
}

} // namespace detail

// N harmonics around the circumference and M axial functions. Every loop is
// unrolled. Works for an eccentricity ratio below 1; the result is not a number
// at 1 and beyond.
template <std::size_t N, std::size_t M> struct GalerkinBearing {
  static_assert(N >= 3 && M >= 1);

  // eq:galerkin-force. T is double, or a dual number in the tests.
  template <class T>
  static Vector<T> force(const Vector<T> &position, const Vector<T> &velocity,
                         const T &speed, const T &kappa) {
    const State<T> state{position, velocity, speed};
    if (state.at_rest)
      return {};
    const auto solution = solve<false>(state, kappa);
    const auto weights = integrate(state, solution.pressure);
    return state.from_frame(
        product(matrix(state, solution.pressure, weights), state.v));
  }

  // The force with eq:galerkin-velocity and eq:galerkin-position.
  template <class T>
  static ForceDerivatives<T> force_derivatives(const Vector<T> &position,
                                               const Vector<T> &velocity,
                                               const T &speed, const T &kappa) {
    const State<T> state{position, velocity, speed};
    ForceDerivatives<T> result{};
    if (state.at_rest) {
      result.velocity = state.matrix_from_frame(
          at_rest(state, solve<false>(state, kappa).pressure));
    } else {
      const auto [pressure, by_eccentricity, by_kappa] =
          solve<true>(state, kappa);
      const auto weights = integrate(state, pressure);
      const Matrix<T> m = matrix(state, pressure, weights);
      result.force = state.from_frame(product(m, state.v));
      result.velocity = state.matrix_from_frame(m);
      result.kappa =
          state.from_frame(product(matrix(state, by_kappa, weights), state.v));

      const Vector<T> along = product(
          matrix_by_eccentricity(state, pressure, by_eccentricity, weights, m),
          state.v);
      const T inverse = 1.0 / state.eccentricity;
      const T coupling = (m[0][1] + m[1][0]) * inverse;
      const T difference = (m[0][0] - m[1][1]) * inverse;
      const auto &[ve, vg] = state.v;
      result.position = state.matrix_from_frame(
          {{{along[0], difference * vg - coupling * ve},
            {along[1], difference * ve + coupling * vg}}});
    }
    detail::add_chain_rule(result, position, speed);
    return result;
  }

private:
  static constexpr auto axial = detail::axial_functions<M>();
  static constexpr auto from_1 = std::views::iota(1uz, N + 1);
  static constexpr auto from_2 = std::views::iota(2uz, N + 1);
  static constexpr auto from_3 = std::views::iota(3uz, N + 1);

  // The journal in the frame of its eccentricity.
  template <class T> struct State {
    T eccentricity{}, d{}, root{}; // eps, D and its square root
    Vector<T> along{};             // i_eps
    Vector<T> v{}; // pure squeeze velocity along i_eps and i_gamma
    bool at_rest{};

    State(const Vector<T> &position, const Vector<T> &velocity,
          const T &speed) {
      using std::sqrt;
      const auto &[x, y] = position;
      const T square = x * x + y * y;
      // Below this the journal is centered, and its frame arbitrary.
      if (square < 1e-16) {
        eccentricity = 1e-8;
        along = {1.0, 0.0};
      } else {
        eccentricity = sqrt(square);
        along = {x / eccentricity, y / eccentricity};
      }
      d = (1.0 - eccentricity) * (1.0 + eccentricity);
      root = sqrt(d);
      const auto &[c, s] = along;
      const T vx = velocity[0] + 0.5 * speed * y;
      const T vy = velocity[1] - 0.5 * speed * x;
      v = {vx * c + vy * s, vy * c - vx * s};
      at_rest = vx * vx + vy * vy < std::numeric_limits<double>::min();
    }

    // Q a
    Vector<T> from_frame(const Vector<T> &a) const {
      const auto &[c, s] = along;
      return {a[0] * c - a[1] * s, a[0] * s + a[1] * c};
    }

    // Q M Q^T
    Matrix<T> matrix_from_frame(const Matrix<T> &m) const {
      const auto &[c, s] = along;
      const Vector<T> x{m[0][0] * c - m[0][1] * s, m[1][0] * c - m[1][1] * s};
      const Vector<T> y{m[0][0] * s + m[0][1] * c, m[1][0] * s + m[1][1] * c};
      const Vector<T> by_x = from_frame(x);
      const Vector<T> by_y = from_frame(y);
      return {{{by_x[0], by_y[0]}, {by_x[1], by_y[1]}}};
    }
  };

  template <class T>
  static Vector<T> product(const Matrix<T> &m, const Vector<T> &a) {
    return {m[0][0] * a[0] + m[0][1] * a[1], m[1][0] * a[0] + m[1][1] * a[1]};
  }

  // The coefficients of cos(n vartheta) in C and of sin(n vartheta) in S
  // (eq:galerkin-mean-pressure), without the factors -2 / D^2 and
  // -2 / D^(3/2).
  template <class T> struct Series {
    std::array<T, N + 1> c{}, s{};
  };

  template <class T> struct Solution {
    Series<T> pressure{}, by_eccentricity{}, by_kappa{};
  };

  // eq:galerkin-matrix and its derivative with respect to eps^2, without
  // lambda: t = first + eps^2 * second on the diagonal, eps * first beside it
  // and eps^2 * first beyond.
  static constexpr double diagonal(std::size_t n) {
    return static_cast<double>(n * n);
  }
  static constexpr double diagonal_square(std::size_t n) {
    return 0.5 * static_cast<double>(n * n) + 2.0;
  }
  static constexpr double beside(std::size_t n) {
    return -static_cast<double>(n * n + n + 1);
  }
  static constexpr double beyond(std::size_t n) {
    return 0.25 * static_cast<double>(n * (n + 2));
  }

  // The linear systems, for all axial functions at once.
  template <bool Derivatives, class T>
  static Solution<T> solve(const State<T> &state, const T &kappa) {
    using L = Lanes<T, M>;
    const T &e = state.eccentricity;
    const T e2 = e * e;
    static constexpr std::array<double, M> eigenvalues = [] {
      std::array<double, M> values{};
      std::ranges::transform(axial, values.begin(),
                             &detail::AxialFunction::eigenvalue);
      return values;
    }();
    static constexpr std::array<double, M> weights = [] {
      std::array<double, M> values{};
      std::ranges::transform(axial, values.begin(),
                             &detail::AxialFunction::weight);
      return values;
    }();
    const L eigenvalue{eigenvalues};
    const L weight{weights};
    const L lambda = L{kappa * kappa * state.d} * eigenvalue;

    // eq:galerkin-elimination, from N down to 2. The products of a pivot with
    // l and k are the elements before the division by it.
    std::array<L, N + 3> inverse{}, l{}, k{}, pivot_l{};
    std::array<T, N + 3> pivot_k{};
    template for (constexpr std::size_t i : from_2) {
      constexpr std::size_t n = N + 2 - i;
      L pivot = L{diagonal(n) + diagonal_square(n) * e2} + lambda;
      L side = beside(n - 1) * e;
      if constexpr (n + 1 <= N) {
        pivot -= pivot_l[n + 1] * l[n + 1];
        side -= pivot_l[n + 1] * k[n + 1];
      }
      if constexpr (n + 2 <= N)
        pivot -= L{pivot_k[n + 2]} * k[n + 2];
      inverse[n] = L{1.0} / pivot;
      pivot_l[n] = side;
      l[n] = side * inverse[n];
      if constexpr (n > 2) {
        pivot_k[n] = beyond(n - 2) * e2;
        k[n] = L{pivot_k[n]} * inverse[n];
      }
    }
    // eq:galerkin-ratios
    std::array<L, N + 1> r{};
    r[1] = 1.0;
    r[2] = -l[2];
    template for (constexpr std::size_t n : from_3) r[n] =
        -(l[n] * r[n - 1] + k[n] * r[n - 2]);

    // eq:galerkin-corner
    const L mu =
        lambda + L{2.25 * e2} - pivot_l[2] * l[2] - L{pivot_k[3]} * k[3];
    const L one_mu = L{1.0} + mu;
    const L scale = L{1.0} / (L{4.0 * e2} * mu + 2.0 * lambda * one_mu);
    const L sine = L{1.0} / (one_mu + L{0.5 * e2});
    const L cosine = 2.0 * lambda * scale;
    const L constant = L{-2.0 * e} * mu * scale;

    Solution<T> result{};
    const L cosine_weight = weight * cosine;
    const L sine_weight = weight * sine;
    result.pressure.c[0] = reduce(weight * constant);
    template for (constexpr std::size_t n : from_1) {
      result.pressure.c[n] = reduce(cosine_weight * r[n]);
      result.pressure.s[n] = reduce(sine_weight * r[n]);
    }

    if constexpr (Derivatives) {
      // A dot is the derivative with respect to eps or kappa.
      const auto differentiate = [&](Series<T> &series, const T &e_dot,
                                     const L &lambda_dot,
                                     const auto &residual) {
        // eq:galerkin-corner-derivative and the first part of
        // eq:galerkin-substitution
        L mu_dot = residual.template operator()<1>() - L { 0.5 * e * e_dot };
        std::array<L, N + 3> y{};
        template for (constexpr std::size_t i : from_2) {
          constexpr std::size_t n = N + 2 - i;
          y[n] = residual.template operator()<n>();
          mu_dot += r[n] * y[n];
          if constexpr (n + 1 <= N)
            y[n] -= l[n + 1] * y[n + 1];
          if constexpr (n + 2 <= N)
            y[n] -= k[n + 2] * y[n + 2];
        }
        std::array<L, N + 1> r_dot{};
        r_dot[2] = -(y[2] * inverse[2]);
        template for (constexpr std::size_t n : from_3) r_dot[n] =
            -(y[n] * inverse[n] + l[n] * r_dot[n - 1] + k[n] * r_dot[n - 2]);

        // eq:galerkin-corner
        const L relative =
            scale * (L{8.0 * e * e_dot} * mu + 2.0 * lambda_dot * one_mu +
                     (L{4.0 * e2} + 2.0 * lambda) * mu_dot);
        const L sine_dot = -(sine * sine * (mu_dot + L{e * e_dot}));
        const L cosine_dot = 2.0 * lambda_dot * scale - cosine * relative;
        const L constant_dot = -2.0 * (L{e_dot} * mu + L{e} * mu_dot) * scale -
                               constant * relative;
        const L cosine_dot_weight = weight * cosine_dot;
        const L sine_dot_weight = weight * sine_dot;
        series.c[0] = reduce(weight * constant_dot);
        template for (constexpr std::size_t n : from_1) {
          series.c[n] =
              reduce(cosine_dot_weight * r[n] + cosine_weight * r_dot[n]);
          series.s[n] = reduce(sine_dot_weight * r[n] + sine_weight * r_dot[n]);
        }
      };
      const L along = L{-2.0 * e / state.d} * lambda;
      const T twice = 2.0 * e;
      // eq:galerkin-residual
      differentiate(result.by_eccentricity, 1.0, along, [&]<std::size_t n>() {
        L total = (L{diagonal_square(n) * twice} + along) * r[n];
        if constexpr (n > 1)
          total += beside(n - 1) * r[n - 1];
        if constexpr (n < N)
          total += beside(n) * r[n + 1];
        if constexpr (n > 2)
          total += L{beyond(n - 2) * twice} * r[n - 2];
        if constexpr (n + 2 <= N)
          total += L{beyond(n) * twice} * r[n + 2];
        return total;
      });
      const L across = L{2.0 / kappa} * lambda;
      differentiate(result.by_kappa, 0.0, across,
                    [&]<std::size_t n>() { return across * r[n]; });
    }
    return result;
  }

  // The beginning and the end of the positive range.
  template <class T> using Ends = Lanes<T, 2>;

  // cos(n vartheta) and sin(n vartheta) at both ends, each from the harmonics
  // of half its order.
  template <class T> struct Harmonics {
    std::array<Ends<T>, N + 2> c{}, s{};

    Harmonics(const Ends<T> &cosine, const Ends<T> &sine) { set(cosine, sine); }

    // In place: a copy of all harmonics would be a call of memcpy.
    void set(const Ends<T> &cosine, const Ends<T> &sine) {
      c[0] = 1.0;
      s[0] = 0.0;
      c[1] = cosine;
      s[1] = sine;
      template for (constexpr std::size_t n : std::views::iota(2uz, N + 2)) {
        constexpr std::size_t a = n / 2;
        constexpr std::size_t b = n - a;
        c[n] = c[a] * c[b] - s[a] * s[b];
        s[n] = s[a] * c[b] + c[a] * s[b];
      }
    }
  };

  // The harmonics at the zeros of U, from the start in the direction theta
  // (eq:galerkin-start).
  template <class T>
  static Harmonics<T> boundaries(const State<T> &state, const Series<T> &u,
                                 const Ends<T> &cosine, const Ends<T> &sine) {
    using E = Ends<T>;
    const E e = state.eccentricity;
    const E thickness = E{1.0} / (E{1.0} + e * cosine);
    Harmonics<T> harmonic{(cosine + e) * thickness,
                          E{state.root} * sine * thickness};
    template for (constexpr int step : {1, 2, 3}) {
      static_cast<void>(step);
      E value = u.c[0];
      E first = 0.0;
      E second = 0.0;
      template for (constexpr std::size_t n : from_1) {
        constexpr auto order = static_cast<double>(n);
        const E even = E{u.c[n]} * harmonic.c[n] + E{u.s[n]} * harmonic.s[n];
        const E odd = E{u.s[n]} * harmonic.c[n] - E{u.c[n]} * harmonic.s[n];
        value += even;
        first += order * odd;
        second -= order * order * even;
      }
      // eq:galerkin-halley, half of the angle
      const E half = -(value * first) / (2.0 * first * first - value * second);
      const E square = half * half;
      const E scale = E{1.0} / (E{1.0} + square);
      const E c = (E{1.0} - square) * scale;
      const E s = 2.0 * half * scale;
      harmonic.set(harmonic.c[1] * c - harmonic.s[1] * s,
                   harmonic.s[1] * c + harmonic.c[1] * s);
    }
    return harmonic;
  }

  // The integrals over the positive range of cos(n vartheta) and
  // sin(n vartheta), and of their products with the vector
  // (cos(vartheta) - eps, sin(vartheta)).
  template <class T> struct Weights {
    std::array<T, N + 2> cosine{}, sine{};
    std::array<T, N + 1> cosine_along{}, cosine_across{}, sine_along{},
        sine_across{};
  };

  template <class T>
  static Weights<T> integrate(const State<T> &state, const Series<T> &p) {
    using std::atan2;
    using std::sqrt;
    // U without a constant factor. That of C and S is negative, so the signs
    // of the coefficients are changed.
    const auto &[ve, vg] = state.v;
    const T size = 1.0 / sqrt(ve * ve + vg * vg);
    const T c = -ve * size;
    const T s = -vg * size;
    const T across = s * state.root;
    Series<T> u{};
    template for (constexpr std::size_t n : std::views::iota(0uz, N + 1)) {
      u.c[n] = c * p.c[n];
      u.s[n] = across * p.s[n];
    }
    // Along -v, less and plus a quarter turn.
    const Harmonics<T> end =
        boundaries<T>(state, u, Ends<T>{std::array<T, 2>{s, -s}},
                      Ends<T>{std::array<T, 2>{-c, c}});
    const T c1 = end.c[1][0];
    const T c2 = end.c[1][1];
    const T s1 = end.s[1][0];
    const T s2 = end.s[1][1];

    Weights<T> w{};
    w.cosine[0] =
        std::numbers::pi + atan2(s1 * c2 - s2 * c1, -(c1 * c2 + s1 * s2));
    template for (constexpr std::size_t n : std::views::iota(1uz, N + 2)) {
      constexpr double factor = 1.0 / static_cast<double>(n);
      w.cosine[n] = factor * (end.s[n][1] - end.s[n][0]);
      w.sine[n] = factor * (end.c[n][0] - end.c[n][1]);
    }
    const T &e = state.eccentricity;
    w.cosine_along[0] = w.cosine[1] - e * w.cosine[0];
    w.cosine_across[0] = w.sine[1];
    template for (constexpr std::size_t n : from_1) {
      w.cosine_along[n] =
          0.5 * (w.cosine[n + 1] + w.cosine[n - 1]) - e * w.cosine[n];
      w.cosine_across[n] = 0.5 * (w.sine[n + 1] - w.sine[n - 1]);
      w.sine_along[n] = 0.5 * (w.sine[n + 1] + w.sine[n - 1]) - e * w.sine[n];
      w.sine_across[n] = 0.5 * (w.cosine[n - 1] - w.cosine[n + 1]);
    }
    return w;
  }

  template <std::size_t Size, class T>
  static T dot(const std::array<T, N + 1> &a, const std::array<T, Size> &b) {
    T result = a[0] * b[0];
    template for (constexpr std::size_t n : from_1) result += a[n] * b[n];
    return result;
  }

  // M of eq:galerkin-force
  template <class T>
  static Matrix<T> matrix(const State<T> &state, const Series<T> &p,
                          const Weights<T> &w) {
    const T scale = -6.0 / (state.d * state.root);
    const T mixed = -6.0 / state.d;
    return {{{scale * dot(p.c, w.cosine_along), mixed * dot(p.s, w.sine_along)},
             {mixed * dot(p.c, w.cosine_across),
              scale * state.d * dot(p.s, w.sine_across)}}};
  }

  // Its derivative with respect to the eccentricity ratio, with constant
  // limits of the integrals (eq:galerkin-leibniz): the first term is that of
  // the coefficients, and the others are those of the factors.
  template <class T>
  static Matrix<T>
  matrix_by_eccentricity(const State<T> &state, const Series<T> &p,
                         const Series<T> &p_dot, const Weights<T> &w,
                         const Matrix<T> &m) {
    Matrix<T> result = matrix(state, p_dot, w);
    const T factor = state.eccentricity / state.d;
    result[0][0] += 3.0 * factor * m[0][0] +
                    6.0 / (state.d * state.root) * dot(p.c, w.cosine);
    result[0][1] += 2.0 * factor * m[0][1] + 6.0 / state.d * dot(p.s, w.sine);
    result[1][0] += 2.0 * factor * m[1][0];
    result[1][1] += factor * m[1][1];
    return result;
  }

  // eq:galerkin-rest
  template <class T>
  static Matrix<T> at_rest(const State<T> &state, const Series<T> &p) {
    const T scale = -3.0 * std::numbers::pi / (state.d * state.root);
    return {{{scale * (p.c[1] - 2.0 * state.eccentricity * p.c[0]), 0.0},
             {0.0, scale * state.d * p.s[1]}}};
  }
};

} // namespace autowhirl::bearings
