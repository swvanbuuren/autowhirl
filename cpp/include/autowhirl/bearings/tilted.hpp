// Force and moment of the film of a journal that tilts within its bearing, by
// Galerkin's method, and their derivatives.
// Equations and labels: docs/theory/bearings/galerkin-tilted.md.
#pragma once

#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <numbers>

#include <autowhirl/bearings/film.hpp>
#include <autowhirl/bearings/tilted_solver.hpp>
#include <autowhirl/lanes.hpp>

namespace autowhirl::bearings {

// The axis of the journal within its bearing: the eccentricity in the middle,
// its change along the length (eq:tilted-motion), and the rates of both.
template <class T> struct AxisMotion {
  Vector<T> position{}, tilt{}, velocity{}, turn{};
};

// The components of the force along x and y, and those of the moment.
template <class T> using ForceMoment = std::array<T, 4>;

// A row for each component of force and moment.
using ForceMomentMatrix = std::array<Vector<double>, 4>;

struct ForceMomentDerivatives {
  ForceMoment<double> force{};
  ForceMomentMatrix position{}, tilt{}, velocity{}, turn{};
  ForceMoment<double> speed{}, kappa{};
};

namespace detail {

// Gauss's quadrature over the length, from -1/2 to 1/2.
template <std::size_t Count> struct Sections {
  std::array<double, Count> z{}, weight{};
};

template <std::size_t Count> consteval Sections<Count> gauss_sections() {
  Sections<Count> result{};
  for (std::size_t i = 0; i < Count; ++i) {
    const auto count = static_cast<long double>(Count);
    long double x =
        -std::cos(std::numbers::pi_v<long double> *
                  (static_cast<long double>(i) + 0.75L) / (count + 0.5L));
    long double slope = 0.0L;
    for (int step = 0; step < 10; ++step) {
      long double before = 1.0L;
      long double value = x;
      for (std::size_t n = 2; n <= Count; ++n) {
        const auto order = static_cast<long double>(n);
        const long double next =
            ((2.0L * order - 1.0L) * x * value - (order - 1.0L) * before) /
            order;
        before = value;
        value = next;
      }
      slope = count * (x * value - before) / (x * x - 1.0L);
      x -= value / slope;
    }
    result.z[i] = static_cast<double>(x / 2.0L);
    result.weight[i] =
        static_cast<double>(1.0L / ((1.0L - x * x) * slope * slope));
  }
  return result;
}

// The axial functions and their slopes, by function and cross-section.
template <std::size_t M, std::size_t Count> struct AxialValues {
  std::array<std::array<double, Count>, M> value{}, slope{};
};

// Orthonormal functions of eq:tilted-axial: Gegenbauer polynomials.
template <std::size_t M, std::size_t Count>
consteval AxialValues<M, Count>
axial_values(const std::array<double, Count> &sections) {
  AxialValues<M, Count> result{};
  for (std::size_t k = 0; k < Count; ++k) {
    const long double x = 2.0L * static_cast<long double>(sections[k]);
    // The polynomial and its slope for this order and the one before.
    long double q = std::sqrt(30.0L);
    long double q_x = 0.0L;
    long double before = 0.0L;
    long double before_x = 0.0L;
    long double b = 0.0L;
    for (std::size_t m = 0; m < M; ++m) {
      const long double factor = (1.0L - x * x) / 4.0L;
      result.value[m][k] = static_cast<double>(factor * q);
      result.slope[m][k] = static_cast<double>(2.0L * factor * q_x - x * q);
      const auto n = static_cast<long double>(m + 1);
      const long double next_b =
          std::sqrt(n * (n + 4.0L) / ((2.0L * n + 3.0L) * (2.0L * n + 5.0L)));
      const long double next = (x * q - b * before) / next_b;
      const long double next_x = (q + x * q_x - b * before_x) / next_b;
      before = q;
      before_x = q_x;
      q = next;
      q_x = next_x;
      b = next_b;
    }
  }
  return result;
}

// eq:tilted-axial-integrals, by the power j of z, and the moments s.
template <std::size_t M> struct AxialIntegrals {
  std::array<std::array<std::array<double, M>, M>, 4> values{}, slopes{};
  std::array<std::array<double, M>, 2> moments{};
};

template <std::size_t M> consteval AxialIntegrals<M> axial_integrals() {
  constexpr auto sections = gauss_sections<M + 4>();
  constexpr auto axial = axial_values<M>(sections.z);
  AxialIntegrals<M> result{};
  for (std::size_t k = 0; k < sections.z.size(); ++k) {
    double weight = sections.weight[k];
    for (std::size_t j = 0; j < 4; ++j) {
      for (std::size_t m = 0; m < M; ++m) {
        if (j < 2)
          result.moments[j][m] += weight * axial.value[m][k];
        for (std::size_t n = 0; n < M; ++n) {
          result.values[j][m][n] +=
              weight * axial.value[m][k] * axial.value[n][k];
          result.slopes[j][m][n] +=
              weight * axial.slope[m][k] * axial.slope[n][k];
        }
      }
      weight *= sections.z[k];
    }
  }
  return result;
}

} // namespace detail

// N harmonics around the circumference, M axial functions and K cross-sections.
// Works as long as the film thickness is positive everywhere. Beyond, the
// result is finite and meaningless until the middle of the journal touches the
// wall, and not a number from there.
template <std::size_t N, std::size_t M, std::size_t K>
struct TiltedGalerkinBearing {
  // eq:tilted-force. T is double, or a dual number in the tests.
  template <class T>
  static ForceMoment<T> force(const AxisMotion<T> &motion, const T &speed,
                              const T &kappa) {
    const State<T> state{motion, speed};
    if (state.at_rest)
      return {};
    const detail::TiltedFactor<T, N, M> factor = factorize(state, kappa);
    const Series<T> pressure = solve_pressure(state, factor);
    const InSections<T> series = in_sections(pressure);
    return state.from_frame(
        integrate(state, series, positive_part(series)).force);
  }

  // The force with eq:tilted-adjoint.
  static ForceMomentDerivatives
  force_derivatives(const AxisMotion<double> &motion, double speed,
                    double kappa) {
    const State<double> state{motion, speed};
    const detail::TiltedFactor<double, N, M> factor = factorize(state, kappa);
    const Series<double> pressure = solve_pressure(state, factor);
    const InSections<double> series = in_sections(pressure);
    // eq:tilted-force is the mean of both directions without squeeze velocity.
    const Harmonics<double> harmonics =
        state.at_rest ? half_turn() : positive_part(series);
    const auto [force, by_factors] = integrate(state, series, harmonics);
    std::array<Series<double>, 4> adjoint = functional(state, harmonics);
    factor.template solve<static_cast<int>(N)>(adjoint);
    return derivatives(state, motion, speed, kappa, pressure, adjoint, force,
                       by_factors);
  }

private:
  // A real function of the angle for each axial function, for n >= 0.
  template <class T> using Series = std::array<detail::Harmonic<T, M>, N + 1>;

  // The same in the cross-sections.
  template <class T>
  using InSections = std::array<detail::Harmonic<T, K>, N + 1>;

  // The integrals of exp(i n vartheta) over the positive ranges.
  template <class T>
  using Harmonics = std::array<detail::Harmonic<T, K>, N + 2>;

  static constexpr auto sections = detail::gauss_sections<K>();
  static constexpr auto axial = detail::axial_values<M>(sections.z);
  static constexpr auto integrals = detail::axial_integrals<M>();

  // The motion in the frame of the eccentricity in the middle.
  template <class T> struct State {
    T eccentricity{}, d{}, root{};   // eps, D and its square root
    Vector<T> along{};               // i_eps
    Vector<T> tilt{}, v{}, v_turn{}; // along i_eps and i_gamma
    bool at_rest{};

    State(const AxisMotion<T> &motion, const T &speed) {
      using std::sqrt;
      const auto &[x, y] = motion.position;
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
      const auto squeeze = [&](const Vector<T> &velocity, const Vector<T> &at) {
        return to_frame({velocity[0] + 0.5 * speed * at[1],
                         velocity[1] - 0.5 * speed * at[0]});
      };
      tilt = to_frame(motion.tilt);
      v = squeeze(motion.velocity, motion.position);
      v_turn = squeeze(motion.turn, motion.tilt);
      at_rest = v[0] * v[0] + v[1] * v[1] + v_turn[0] * v_turn[0] +
                    v_turn[1] * v_turn[1] <
                std::numeric_limits<double>::min();
    }

    Vector<T> to_frame(const Vector<T> &a) const {
      const auto &[c, s] = along;
      return {a[0] * c + a[1] * s, a[1] * c - a[0] * s};
    }

    ForceMoment<T> from_frame(const ForceMoment<T> &a) const {
      const auto &[c, s] = along;
      return {a[0] * c - a[1] * s, a[0] * s + a[1] * c, a[2] * c - a[3] * s,
              a[2] * s + a[3] * c};
    }
  };

  // The coefficient of exp(i n vartheta) for n = 0 to Size - 1.
  template <class T, std::size_t Size> struct Circular {
    std::array<T, Size> re{}, im{};
  };

  template <class T, std::size_t A, std::size_t B>
  static Circular<T, A + B - 1> multiply(const Circular<T, A> &a,
                                         const Circular<T, B> &b) {
    Circular<T, A + B - 1> result{};
    for (std::size_t i = 0; i < A; ++i)
      for (std::size_t j = 0; j < B; ++j) {
        result.re[i + j] += a.re[i] * b.re[j] - a.im[i] * b.im[j];
        result.im[i + j] += a.re[i] * b.im[j] + a.im[i] * b.re[j];
        // The harmonics i and -j, which are the conjugates of -i and j.
        if (i >= j && j > 0) {
          result.re[i - j] += a.re[i] * b.re[j] + a.im[i] * b.im[j];
          result.im[i - j] += a.im[i] * b.re[j] - a.re[i] * b.im[j];
        }
        if (j >= i && i > 0) {
          result.re[j - i] += a.re[i] * b.re[j] + a.im[i] * b.im[j];
          result.im[j - i] += a.re[i] * b.im[j] - a.im[i] * b.re[j];
        }
      }
    return result;
  }

  // The matrices P and Q of eq:tilted-complex, divided by 2 pi, and the
  // factorization.
  template <class T>
  static detail::TiltedFactor<T, N, M> factorize(const State<T> &state,
                                                 const T &kappa) {
    using Factor = detail::TiltedFactor<T, N, M>;
    using L = Lanes<T, M>;
    const T &e = state.eccentricity;
    const T &d = state.d;
    const auto &[along, across] = state.tilt;
    const Circular<T, 2> g{.re = {1.0, -0.5 * e}, .im = {}};
    const Circular<T, 2> slope{.re = {}, .im = {0.0, -0.5 * e}};
    const Circular<T, 2> r{.re = {-e * along, 0.5 * along},
                           .im = {0.0, -0.5 * state.root * across}};
    const Circular<T, 3> square = multiply(g, g);
    const Circular<T, 3> mixed = multiply(g, slope);
    const Circular<T, 3> slope_square = multiply(slope, slope);

    typename Factor::Blocks slopes{};
    typename Factor::Blocks values{};
    const auto add = [&]<std::size_t J>(const Circular<T, J + 1> &power,
                                        const T &factor) {
      const Circular<T, J + 3> p = multiply(power, square);
      const Circular<T, J + 3> q = multiply(power, mixed);
      const Circular<T, J + 3> s = multiply(power, slope_square);
      for (std::size_t distance = 0; distance < J + 3; ++distance) {
        // The mean of a function times exp(i d vartheta) is the conjugate of
        // its coefficient d.
        const double twice = 2.0 * static_cast<double>(distance);
        const L p_re = factor * p.re[distance];
        const L p_im = -(factor * p.im[distance]);
        const L q_re = factor * (4.0 * s.re[distance] + twice * q.im[distance]);
        const L q_im = factor * (twice * q.re[distance] - 4.0 * s.im[distance]);
        L w_re = 0.0;
        L w_im = 0.0;
        if (distance <= J) {
          const T axial_factor = factor * (kappa * kappa * d);
          w_re = axial_factor * power.re[distance];
          w_im = -(axial_factor * power.im[distance]);
        }
        for (std::size_t m = 0; m < M; ++m) {
          const L z{integrals.values[J][m]};
          const L y{integrals.slopes[J][m]};
          auto &[slopes_re, slopes_im] = slopes[distance][m];
          auto &[values_re, values_im] = values[distance][m];
          store(L{slopes_re} + p_re * z, slopes_re);
          store(L{slopes_im} + p_im * z, slopes_im);
          store(L{values_re} + q_re * z + w_re * y, values_re);
          store(L{values_im} + q_im * z + w_im * y, values_im);
        }
      }
    };
    const Circular<T, 3> r2 = multiply(r, r);
    add.template operator()<0>({.re = {1.0}, .im = {}}, d * d * d);
    add.template operator()<1>(r, 3.0 * d * d);
    add.template operator()<2>(r2, 3.0 * d);
    add.template operator()<3>(multiply(r2, r), 1.0);
    return Factor{slopes, values};
  }

  // Solves eq:tilted-system, with the right-hand side divided by 2 pi.
  template <class T>
  static Series<T> solve_pressure(const State<T> &state,
                                  const detail::TiltedFactor<T, N, M> &factor) {
    std::array<Series<T>, 1> result{};
    for (std::size_t m = 0; m < M; ++m) {
      const auto [along, across] = axial_velocity(state, m);
      result[0][0].re[m] = 2.0 * state.d * state.eccentricity * along;
      result[0][1].re[m] = -(state.d * along);
      result[0][1].im[m] = state.d * state.root * across;
    }
    factor.template solve<1>(result);
    return result[0];
  }

  // s_m v + s_m' v_turn of eq:tilted-elements
  template <class T>
  static Vector<T> axial_velocity(const State<T> &state, std::size_t m) {
    const double s = integrals.moments[0][m];
    const double s_turn = integrals.moments[1][m];
    return {s * state.v[0] + s_turn * state.v_turn[0],
            s * state.v[1] + s_turn * state.v_turn[1]};
  }

  // eq:tilted-section, in the sections with these values of the axial
  // functions.
  template <class T, std::size_t Count>
  static std::array<detail::Harmonic<T, Count>, N + 1>
  evaluate(const Series<T> &series,
           const std::array<std::array<double, Count>, M> &functions) {
    using L = Lanes<T, Count>;
    std::array<detail::Harmonic<T, Count>, N + 1> result{};
    for (std::size_t n = 0; n <= N; ++n) {
      L re = 0.0;
      L im = 0.0;
      for (std::size_t m = 0; m < M; ++m) {
        const L z{functions[m]};
        re += z * L{series[n].re[m]};
        im += z * L{series[n].im[m]};
      }
      store(re, result[n].re);
      store(im, result[n].im);
    }
    return result;
  }

  template <class T> static InSections<T> in_sections(const Series<T> &series) {
    return evaluate(series, axial.value);
  }

  // The angles at which the sign of the pressure is evaluated.
  static constexpr std::size_t angles = 64;
  static constexpr double spacing = 2.0 * std::numbers::pi / angles;

  // cos(n x) and sin(n x) at the angles of the first half turn.
  struct Waves {
    std::array<std::array<double, N + 1>, angles / 2 + 1> cosine{}, sine{};
  };
  static constexpr Waves waves = [] {
    Waves result{};
    for (std::size_t i = 0; i <= angles / 2; ++i)
      for (std::size_t n = 0; n <= N; ++n) {
        const double x = static_cast<double>(i * n % angles) * spacing;
        result.cosine[i][n] = std::cos(x);
        result.sine[i][n] = std::sin(x);
      }
    return result;
  }();

  // The boundaries of one positive range in each section, or a point if the
  // section has no more of them.
  template <class T> struct Ranges {
    std::array<T, K> begin{}, end{};
    std::array<double, K> exists{};
  };

  // The integrals over all positive ranges.
  template <class T> static Harmonics<T> positive_part(const InSections<T> &u) {
    using L = Lanes<T, K>;
    std::array<std::array<T, K>, angles> value{};
    for (std::size_t i = 0; i <= angles / 2; ++i) {
      L even = 0.5 * L{u[0].re};
      L odd = 0.0;
      for (std::size_t n = 1; n <= N; ++n) {
        even += waves.cosine[i][n] * L{u[n].re};
        odd += waves.sine[i][n] * L{u[n].im};
      }
      store(even - odd, value[i]);
      if (i > 0)
        store(even + odd, value[angles - i]);
    }

    // Bit i tells whether the pressure is positive at angle i.
    std::array<std::uint64_t, K> rises{};
    std::array<std::uint64_t, K> falls{};
    Harmonics<T> result{};
    for (std::size_t k = 0; k < K; ++k) {
      std::uint64_t positive = 0;
      for (std::size_t i = 0; i < angles; ++i)
        positive |= std::uint64_t{value[i][k] > 0.0} << i;
      const std::uint64_t following = std::rotr(positive, 1);
      rises[k] = ~positive & following;
      falls[k] = positive & ~following;
      if (positive == ~std::uint64_t{0})
        result[0].re[k] = 2.0 * std::numbers::pi;
    }

    // The straight line between two angles, the first one below a full turn.
    const auto start = [&](std::size_t k, std::size_t i) {
      const T &before = value[i % angles][k];
      const T &after = value[(i + 1) % angles][k];
      return spacing * (static_cast<double>(i) + before / (before - after));
    };
    while (std::ranges::any_of(rises, [](auto left) { return left != 0; })) {
      Ranges<T> ranges{};
      for (std::size_t k = 0; k < K; ++k)
        if (rises[k] != 0) {
          const int first = std::countr_zero(rises[k]);
          const int width = std::countr_zero(std::rotr(falls[k], first));
          ranges.begin[k] = start(k, static_cast<std::size_t>(first));
          ranges.end[k] = start(k, static_cast<std::size_t>(first + width));
          ranges.exists[k] = 1.0;
          rises[k] &= rises[k] - 1;
        }
      add_ranges(u, ranges, result);
    }
    return result;
  }

  // cos(n x) and sin(n x) in all sections, each from the harmonics of half
  // its order.
  template <class T>
  static Harmonics<T> harmonics_at(const std::array<T, K> &angle) {
    using L = Lanes<T, K>;
    using std::cos;
    using std::sin;
    Harmonics<T> result{};
    result[0].re.fill(1.0);
    for (std::size_t k = 0; k < K; ++k) {
      result[1].re[k] = cos(angle[k]);
      result[1].im[k] = sin(angle[k]);
    }
    for (std::size_t n = 2; n <= N + 1; ++n) {
      const auto &a = result[n / 2];
      const auto &b = result[n - n / 2];
      store(L{a.re} * L{b.re} - L{a.im} * L{b.im}, result[n].re);
      store(L{a.im} * L{b.re} + L{a.re} * L{b.im}, result[n].im);
    }
    return result;
  }

  // Three steps of eq:tilted-step, to a rising (side 1) or falling (-1) zero.
  template <class T>
  static Harmonics<T> correct(const InSections<T> &u, std::array<T, K> &angle,
                              const std::array<double, K> &exists,
                              double side) {
    using L = Lanes<T, K>;
    using std::max;
    using std::sqrt;
    Harmonics<T> wave = harmonics_at(angle);
    for (int step = 0; step < 3; ++step) {
      L value = 0.5 * L{u[0].re};
      L first = 0.0;
      L second = 0.0;
      for (std::size_t n = 1; n <= N; ++n) {
        const auto order = static_cast<double>(n);
        const L re = L{u[n].re} * L{wave[n].re} - L{u[n].im} * L{wave[n].im};
        const L im = L{u[n].re} * L{wave[n].im} + L{u[n].im} * L{wave[n].re};
        value += re;
        first -= order * im;
        second -= order * order * re;
      }
      std::array<T, K> values{};
      std::array<T, K> firsts{};
      std::array<T, K> seconds{};
      store(value, values);
      store(first, firsts);
      store(second, seconds);
      for (std::size_t k = 0; k < K; ++k)
        if (exists[k] > 0.0) {
          const T radicand =
              firsts[k] * firsts[k] - 2.0 * values[k] * seconds[k];
          const T root = radicand > 0.0 ? T{sqrt(radicand)} : T{0.0};
          angle[k] -= 2.0 * values[k] / (firsts[k] + side * root);
        }
      wave = harmonics_at(angle);
    }
    return wave;
  }

  // Adds the integrals between the corrected boundaries.
  template <class T>
  static void add_ranges(const InSections<T> &u, Ranges<T> &ranges,
                         Harmonics<T> &result) {
    using L = Lanes<T, K>;
    const Harmonics<T> begin = correct(u, ranges.begin, ranges.exists, 1.0);
    const Harmonics<T> end = correct(u, ranges.end, ranges.exists, -1.0);
    for (std::size_t k = 0; k < K; ++k)
      result[0].re[k] += ranges.end[k] - ranges.begin[k];
    for (std::size_t n = 1; n <= N + 1; ++n) {
      const L factor = 1.0 / static_cast<double>(n);
      auto &[re, im] = result[n];
      store(L{re} + factor * (L{end[n].im} - L{begin[n].im}), re);
      store(L{im} + factor * (L{begin[n].re} - L{end[n].re}), im);
    }
  }

  // Half of the full turn in every section.
  static Harmonics<double> half_turn() {
    Harmonics<double> result{};
    result[0].re.fill(std::numbers::pi);
    return result;
  }

  // The integral over the positive range of exp(i n vartheta) times the
  // vector (cos(vartheta) - eps, sin(vartheta)).
  template <class T> struct Projection {
    detail::Harmonic<T, K> along{}, across{};
  };

  template <class T>
  static Projection<T> project(const State<T> &state, const Harmonics<T> &w,
                               std::size_t n) {
    using L = Lanes<T, K>;
    const auto &above = w[n + 1];
    const auto &below = w[n == 0 ? 1 : n - 1];
    const L below_re{below.re};
    const L below_im = n == 0 ? -L{below.im} : L{below.im};
    const L e = state.eccentricity;
    Projection<T> result{};
    store(0.5 * (L{above.re} + below_re) - e * L{w[n].re}, result.along.re);
    store(0.5 * (L{above.im} + below_im) - e * L{w[n].im}, result.along.im);
    store(0.5 * (L{above.im} - below_im), result.across.re);
    store(0.5 * (below_re - L{above.re}), result.across.im);
    return result;
  }

  // Force and moment in the frame of the eccentricity (eq:tilted-force), and
  // their derivative with respect to its size for constant coefficients.
  template <class T> struct Integral {
    ForceMoment<T> force{}, by_eccentricity{};
  };

  template <class T>
  static Integral<T> integrate(const State<T> &state, const InSections<T> &u,
                               const Harmonics<T> &w) {
    using L = Lanes<T, K>;
    L along = 0.0;
    L across = 0.0;
    L mean = 0.0;
    for (std::size_t n = 0; n <= N; ++n) {
      const Projection<T> p = project(state, w, n);
      const L factor = n == 0 ? 1.0 : 2.0; // for the harmonic -n
      const L re = factor * L{u[n].re};
      const L im = factor * L{u[n].im};
      along += re * L{p.along.re} - im * L{p.along.im};
      across += re * L{p.across.re} - im * L{p.across.im};
      mean += re * L{w[n].re} - im * L{w[n].im};
    }
    const L weight{sections.weight};
    const L arm{sections.z};
    const T scale = 3.0 * state.root;
    const T scale_across = 3.0 * state.d;
    Integral<T> result{};
    result.force = {scale * reduce(weight * along),
                    scale_across * reduce(weight * across),
                    scale * reduce(weight * arm * along),
                    scale_across * reduce(weight * arm * across)};
    const T relative = -(state.eccentricity / state.d);
    result.by_eccentricity = {
        relative * result.force[0] - scale * reduce(weight * mean),
        2.0 * relative * result.force[1],
        relative * result.force[2] - scale * reduce(weight * arm * mean),
        2.0 * relative * result.force[3]};
    return result;
  }

  // The conjugate of L in eq:tilted-functional.
  static std::array<Series<double>, 4> functional(const State<double> &state,
                                                  const Harmonics<double> &w) {
    using L = Lanes<double, M>;
    std::array<Series<double>, 4> result{};
    for (std::size_t n = 0; n <= N; ++n) {
      const Projection<double> p = project(state, w, n);
      template for (constexpr std::size_t row : {0uz, 1uz}) {
        const auto &part = row == 0 ? p.along : p.across;
        const double scale = 3.0 * (row == 0 ? state.root : state.d);
        L re = 0.0;
        L im = 0.0;
        L moment_re = 0.0;
        L moment_im = 0.0;
        for (std::size_t k = 0; k < K; ++k) {
          const L z{functions_in_section[k]};
          const double weight = scale * sections.weight[k];
          const L part_re = z * (weight * part.re[k]);
          const L part_im = z * (weight * part.im[k]);
          re += part_re;
          im -= part_im;
          moment_re += part_re * sections.z[k];
          moment_im -= part_im * sections.z[k];
        }
        store(re, result[row][n].re);
        store(im, result[row][n].im);
        store(moment_re, result[row + 2][n].re);
        store(moment_im, result[row + 2][n].im);
      }
    }
    return result;
  }

  static constexpr auto functions_in_section = [] {
    std::array<std::array<double, M>, K> result{};
    for (std::size_t k = 0; k < K; ++k)
      for (std::size_t m = 0; m < M; ++m)
        result[k][m] = axial.value[m][k];
    return result;
  }();

  // Functions of the angle at the nodes of a quadrature that is exact for all
  // integrals along the bearing. Two harmonics more than the pressure, and a
  // zero after them.
  static constexpr std::size_t nodes = M + 4;
  static constexpr auto exact = detail::gauss_sections<nodes>();
  static constexpr auto exact_axial = detail::axial_values<M>(exact.z);
  using Nodes = Lanes<double, nodes>;
  struct NodeValue {
    Nodes re = 0.0;
    Nodes im = 0.0;
  };
  using Field = std::array<NodeValue, N + 4>;

  // The operator G of eq:tilted-circumference, and its derivative with respect
  // to the eccentricity ratio.
  struct Operator {
    Field value{}, by_eccentricity{};
  };

  static Field
  field(const Series<double> &series,
        const std::array<std::array<double, nodes>, M> &functions) {
    Field result{};
    for (std::size_t n = 0; n <= N; ++n)
      for (std::size_t m = 0; m < M; ++m) {
        const Nodes z{functions[m]};
        result[n].re += z * series[n].re[m];
        result[n].im += z * series[n].im[m];
      }
    return result;
  }

  // i (n u_n + eps (...)), with u_(-1) the conjugate of u_1.
  static Operator apply(double e, const Field &u) {
    Operator result{};
    for (std::size_t n = 0; n <= N + 1; ++n) {
      const auto order = static_cast<double>(n);
      const double lower = -0.5 * (order + 1.0);
      const double upper = -0.5 * (order - 1.0);
      const NodeValue &below = u[n == 0 ? 1 : n - 1];
      const Nodes below_im = n == 0 ? -below.im : below.im;
      const Nodes re = lower * below.re + upper * u[n + 1].re;
      const Nodes im = lower * below_im + upper * u[n + 1].im;
      result.by_eccentricity[n] = {-im, re};
      result.value[n] = {-(order * u[n].im + e * im), order * u[n].re + e * re};
    }
    return result;
  }

  // The film q = D + z r times a function of the angle.
  struct Film {
    Nodes mean = 0.0;
    NodeValue first{};

    explicit Film(const State<double> &state) {
      const Nodes z{exact.z};
      const auto &[along, across] = state.tilt;
      mean = state.d - z * (state.eccentricity * along);
      first = {z * (0.5 * along), z * (-0.5 * state.root * across)};
    }

    Field operator()(const Field &u) const {
      Field result{};
      for (std::size_t n = 0; n <= N + 2; ++n) {
        const NodeValue &below = u[n == 0 ? 1 : n - 1];
        const Nodes below_im = n == 0 ? -below.im : below.im;
        const NodeValue &above = u[n + 1];
        result[n] = {mean * u[n].re + first.re * (below.re + above.re) -
                         first.im * (below_im - above.im),
                     mean * u[n].im + first.re * (below_im + above.im) +
                         first.im * (below.re - above.re)};
      }
      return result;
    }
  };

  // The mean over the angle of the product of two real functions.
  static Nodes mean(const Field &a, const Field &b) {
    Nodes sum = 0.0;
    for (std::size_t n = 1; n <= N + 1; ++n)
      sum += a[n].re * b[n].re + a[n].im * b[n].im;
    return a[0].re * b[0].re + 2.0 * sum;
  }

  // The coefficient of exp(i vartheta) in that product.
  static NodeValue first_harmonic(const Field &a, const Field &b) {
    NodeValue sum{};
    for (std::size_t n = 0; n <= N + 1; ++n) {
      sum.re += a[n].re * b[n + 1].re + a[n].im * b[n + 1].im;
      sum.im += a[n].re * b[n + 1].im - a[n].im * b[n + 1].re;
      if (n > 0) {
        sum.re += a[n].re * b[n - 1].re + a[n].im * b[n - 1].im;
        sum.im += a[n].im * b[n - 1].re - a[n].re * b[n - 1].im;
      }
    }
    return sum;
  }

  // eq:tilted-adjoint. The products with the derivatives of the matrix are
  // integrals of q^3 (G lambda G u + kappa^2 D lambda_z u_z).
  static ForceMomentDerivatives
  derivatives(const State<double> &state, const AxisMotion<double> &motion,
              double speed, double kappa, const Series<double> &pressure,
              const std::array<Series<double>, 4> &adjoint,
              const ForceMoment<double> &force,
              const ForceMoment<double> &by_factors) {
    const double e = state.eccentricity;
    const double d = state.d;
    const double root = state.root;
    const auto &[along, across] = state.tilt;
    const double axial_factor = kappa * kappa * d;
    const Nodes z{exact.z};
    const Nodes weight{exact.weight};

    const Film film{state};
    const Operator around = apply(e, field(pressure, exact_axial.value));
    const Field around_2 = film(film(around.value));
    const Field around_3 = film(around_2);
    const Field around_dot = film(film(film(around.by_eccentricity)));
    const Field slope_2 = film(film(field(pressure, exact_axial.slope)));
    const Field slope_3 = film(slope_2);

    // Rows in the frame of the eccentricity, columns along and across it.
    std::array<ForceMoment<double>, 9> local{};
    for (std::size_t row = 0; row < 4; ++row) {
      const Series<double> &lambda = adjoint[row];
      const Operator test = apply(e, field(lambda, exact_axial.value));
      const Field test_slope = field(lambda, exact_axial.slope);

      const Nodes density =
          mean(test.value, around_2) + axial_factor * mean(test_slope, slope_2);
      const NodeValue part = first_harmonic(test.value, around_2);
      const NodeValue slope_part = first_harmonic(test_slope, slope_2);
      const Nodes cosine = part.re + axial_factor * slope_part.re;
      const Nodes sine = -(part.im + axial_factor * slope_part.im);
      const double slopes = reduce(weight * mean(test_slope, slope_3));

      // The products with the derivatives of the right-hand side.
      double by_e = by_factors[row];
      Vector<double> by_v{};
      Vector<double> by_turn{};
      for (std::size_t m = 0; m < M; ++m) {
        const double constant = lambda[0].re[m];
        const double re = lambda[1].re[m];
        const double im = lambda[1].im[m];
        const double unit_along = 2.0 * d * (e * constant - re);
        const double unit_across = 2.0 * d * root * im;
        by_v[0] += integrals.moments[0][m] * unit_along;
        by_v[1] += integrals.moments[0][m] * unit_across;
        by_turn[0] += integrals.moments[1][m] * unit_along;
        by_turn[1] += integrals.moments[1][m] * unit_across;
        const auto [v_along, v_across] = axial_velocity(state, m);
        by_e += 2.0 * (1.0 - 3.0 * e * e) * v_along * constant +
                4.0 * e * v_along * re - 6.0 * e * root * v_across * im;
      }
      by_e -= reduce(weight * (3.0 * ((-2.0 * e - z * along) * density -
                                      z * (e / root * across) * sine) +
                               mean(test.by_eccentricity, around_3) +
                               mean(test.value, around_dot)));
      by_e += 2.0 * e * kappa * kappa * slopes;
      const Vector<double> by_tilt{
          -3.0 * reduce(weight * z * (cosine - e * density)),
          -3.0 * root * reduce(weight * z * sine)};

      // eq:tilted-turn; the first term follows below.
      const auto turned = [](const Vector<double> &row_of,
                             const Vector<double> &a) {
        return row_of[1] * a[0] - row_of[0] * a[1];
      };
      // S F: the components (F_along, F_across) become (-F_across, F_along).
      const double own = row % 2 == 0 ? -force[row + 1] : force[row - 1];
      const double by_side =
          (own - turned(by_tilt, state.tilt) - turned(by_v, state.v) -
           turned(by_turn, state.v_turn)) /
          e;
      const std::array<double, 9> columns{
          by_e,       by_side,    by_tilt[0],
          by_tilt[1], by_v[0],    by_v[1],
          by_turn[0], by_turn[1], -2.0 * kappa * d * slopes};
      for (std::size_t col = 0; col < 9; ++col)
        local[col][row] = columns[col];
    }

    ForceMomentDerivatives result{};
    result.force = state.from_frame(force);
    for (ForceMoment<double> &column : local)
      column = state.from_frame(column);
    const auto &[c, s] = state.along;
    const auto global = [&](std::size_t col) {
      ForceMomentMatrix matrix{};
      for (std::size_t row = 0; row < 4; ++row)
        matrix[row] = {local[col][row] * c - local[col + 1][row] * s,
                       local[col][row] * s + local[col + 1][row] * c};
      return matrix;
    };
    result.position = global(0);
    result.tilt = global(2);
    result.velocity = global(4);
    result.turn = global(6);
    result.kappa = local[8];
    // Position, tilt and speed also change the pure squeeze velocities.
    const auto &[x, y] = motion.position;
    const auto &[tilt_x, tilt_y] = motion.tilt;
    for (std::size_t row = 0; row < 4; ++row) {
      result.speed[row] =
          0.5 * (result.velocity[row][0] * y - result.velocity[row][1] * x +
                 result.turn[row][0] * tilt_y - result.turn[row][1] * tilt_x);
      result.position[row][0] -= 0.5 * speed * result.velocity[row][1];
      result.position[row][1] += 0.5 * speed * result.velocity[row][0];
      result.tilt[row][0] -= 0.5 * speed * result.turn[row][1];
      result.tilt[row][1] += 0.5 * speed * result.turn[row][0];
    }
    return result;
  }
};

} // namespace autowhirl::bearings
