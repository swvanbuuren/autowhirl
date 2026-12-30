// The lubricant films (docs/theory/bearings/).
#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>

#include <catch2/catch_template_test_macros.hpp>
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include <autowhirl/bearings/galerkin.hpp>
#include <autowhirl/bearings/hybrid.hpp>
#include <autowhirl/bearings/long.hpp>
#include <autowhirl/bearings/short.hpp>
#include <autowhirl/dual.hpp>

#include "reference.hpp"

using autowhirl::Dual;
using autowhirl::bearings::GalerkinBearing;
using autowhirl::bearings::HybridBearing;
using autowhirl::bearings::LongBearing;
using autowhirl::bearings::ShortBearing;
using autowhirl::bearings::Vector;
using Catch::Matchers::WithinAbs;
using Catch::Matchers::WithinRel;

namespace {

using std::numbers::pi;

// The size of tools/make_reference_force.py.
using Galerkin = GalerkinBearing<24, 4>;

// The largest difference between two groups of values, relative to the
// largest reference value: single elements can be zero.
template <std::size_t N>
double error(const std::array<double, N> &values,
             const std::array<double, N> &reference) {
  double difference = 0.0;
  double size = 0.0;
  for (std::size_t i = 0; i < N; ++i) {
    difference = std::max(difference, std::abs(values[i] - reference[i]));
    size = std::max(size, std::abs(reference[i]));
  }
  return size > 0.0 ? difference / size : difference;
}

std::array<double, 4> flat(const autowhirl::bearings::Matrix<double> &m) {
  return {m[0][0], m[0][1], m[1][0], m[1][1]};
}

// What differs between the bearings. The impedances are those for
// 4 kappa^2 = 1.
struct Expected {
  const char *reference{};
  double center{}; // eq:short-bearing-center and the like
  double wall{};   // when leaving the wall: 8/15 from I_nn, 3 4/3 from H_nn
  double accuracy = 1e-11; // at the center
  double at_wall = 3e-10;
};

template <class Bearing> constexpr Expected expected{};
template <>
constexpr Expected expected<ShortBearing>{"short_bearing.csv", pi, 8.0 / 15.0,
                                          1e-11, 1e-11};
template <>
constexpr Expected expected<LongBearing>{"long_bearing.csv", 3.0 * pi, 4.0};
template <>
constexpr Expected expected<HybridBearing>{"hybrid_bearing.csv", 0.75 * pi,
                                           1.0 / (15.0 / 8.0 + 1.0 / 4.0)};
// The kernel moves a centered journal to an eccentricity of 1e-8. No value
// for a journal that touches the wall.
template <>
constexpr Expected expected<Galerkin>{.reference = "galerkin_bearing.csv",
                                      .center = {},
                                      .wall = {},
                                      .accuracy = 1e-7,
                                      .at_wall = 3e-10};

} // namespace

// 40-digit numerical integration, up to an eccentricity of 0.9999 and in all
// directions of the squeeze velocity (tools/make_reference_force.py).
TEMPLATE_TEST_CASE("bearings: force and derivatives match the integrals", "",
                   ShortBearing, LongBearing, HybridBearing, Galerkin) {
  for (const auto &row : read_reference<20>(expected<TestType>.reference)) {
    const auto &[x, y, vx, vy, speed, kappa, fx, fy, e00, e01, e10, e11, v00,
                 v01, v10, v11, s0, s1, k0, k1] = row;
    CAPTURE(x, y, vx, vy, speed, kappa);
    const Vector<double> position{x, y};
    const Vector<double> velocity{vx, vy};

    const auto force = TestType::force(position, velocity, speed, kappa);
    const auto all =
        TestType::force_derivatives(position, velocity, speed, kappa);

    // The accuracy that the page states for the functions.
    const double eccentricity = std::hypot(x, y);
    const double limit = eccentricity < 1e-7    ? expected<TestType>.accuracy
                         : eccentricity < 0.995 ? 1e-11
                                                : expected<TestType>.at_wall;
    CHECK(error(force, {fx, fy}) < limit);
    CHECK(error(all.force, {fx, fy}) < limit);
    CHECK(error(flat(all.position), {e00, e01, e10, e11}) < limit);
    CHECK(error(flat(all.velocity), {v00, v01, v10, v11}) < limit);
    CHECK(error(all.speed, {s0, s1}) < limit);
    CHECK(error(all.kappa, {k0, k1}) < limit);
  }
}

// Derivatives of the implemented force, on both sides of the switch to the
// series at s = 0.1.
TEMPLATE_TEST_CASE("bearings: derivatives match dual numbers", "", ShortBearing,
                   LongBearing, HybridBearing, Galerkin) {
  const double s = GENERATE(0.05, 0.0999, 0.1001, 0.5);
  const double angle = GENERATE(0.0, 0.4, 2.0, 4.0);
  // Squeeze velocity along the angle, eps_n = 0.9 against it.
  const double n = 0.9;
  const double t = std::sqrt(std::max(0.0, 1.0 - n * n * (1.0 + s)));
  const double c = std::cos(angle);
  const double d = std::sin(angle);
  const Vector<double> position{-n * c + t * d, -n * d - t * c};
  const double speed = 1.7;
  const double kappa = 0.8;
  const Vector<double> velocity{0.3 * c - 0.5 * speed * position[1],
                                0.3 * d + 0.5 * speed * position[0]};

  using D = Dual<6>;
  const auto dual = TestType::template force<D>(
      {D::variable(position[0], 0), D::variable(position[1], 1)},
      {D::variable(velocity[0], 2), D::variable(velocity[1], 3)},
      D::variable(speed, 4), D::variable(kappa, 5));
  const auto all =
      TestType::force_derivatives(position, velocity, speed, kappa);

  for (const std::size_t i : {0uz, 1uz}) {
    const std::array<double, 6> derivatives{
        all.position[i][0], all.position[i][1], all.velocity[i][0],
        all.velocity[i][1], all.speed[i],       all.kappa[i]};
    // Differentiating the recurrence loses one more factor D of digits.
    CHECK(error(derivatives, dual[i].derivative) < 1e-9);
  }
}

// eq:short-bearing-zero-velocity, eq:long-bearing-zero-velocity and
// eq:galerkin-rest are the mean of the limits from opposite directions.
TEMPLATE_TEST_CASE("bearings: derivatives without squeeze velocity", "",
                   ShortBearing, LongBearing, Galerkin) {
  const Vector<double> position{0.3, -0.5};
  const double speed = 2.0;
  const double kappa = 0.5;
  // Whirl with half the speed.
  const Vector<double> velocity{-position[1], position[0]};
  const auto approach = [&](double step) {
    return TestType::force_derivatives(
        position, {velocity[0] + step, velocity[1] + 2 * step}, speed, kappa);
  };

  const auto result =
      TestType::force_derivatives(position, velocity, speed, kappa);
  const auto before = flat(approach(-1e-9).velocity);
  const auto after = flat(approach(1e-9).velocity);

  CHECK(result.force == Vector<double>{0.0, 0.0});
  std::array<double, 4> mean{};
  for (std::size_t i = 0; i < 4; ++i)
    mean[i] = 0.5 * (before[i] + after[i]);
  // The velocity of 1e-9 is a difference of numbers near 1.
  CHECK(error(flat(result.velocity), mean) < 1e-6);
}

// eq:hybrid-bearing-zero-velocity, along and across the eccentricity.
TEST_CASE("hybrid bearing: damping without squeeze velocity is combined") {
  const double kappa = GENERATE(0.5, 2.0);
  const double e = GENERATE(0.4, 0.95);
  const auto damping = [&]<class Bearing>() {
    return flat(
        Bearing::template force_derivatives<double>({e, 0}, {0, 0}, 0, kappa)
            .velocity);
  };

  const auto s = damping.template operator()<ShortBearing>();
  const auto l = damping.template operator()<LongBearing>();
  const auto hybrid = damping.template operator()<HybridBearing>();

  CHECK(error(hybrid, {1 / (1 / s[0] + 1 / l[0]), 0, 0,
                       1 / (1 / s[3] + 1 / l[3])}) < 1e-14);
}

TEMPLATE_TEST_CASE("bearings: a centered journal at rest is damped", "",
                   ShortBearing, LongBearing, HybridBearing) {
  const auto result =
      TestType::template force_derivatives<double>({0, 0}, {0, 0}, 3.0, 0.5);

  // v = eps' - speed/2 S eps
  constexpr double c = expected<TestType>.center;
  CHECK(error(flat(result.velocity), {-c, 0, 0, -c}) < 1e-15);
  CHECK(error(flat(result.position), {0, -1.5 * c, 1.5 * c, 0}) < 1e-15);
}

// The short bearing for L/D -> 0 and the long one for L/D -> infinity.
TEST_CASE("hybrid bearing: contains the short and the long bearing") {
  const Vector<double> position{0.3, -0.5};
  const Vector<double> velocity{0.4, 0.2};
  const auto force = [&]<class Bearing>(double kappa) {
    return Bearing::template force<double>(position, velocity, 2.0, kappa);
  };

  // The ratio of both impedances is of the order kappa^2.
  CHECK(error(force.template operator()<HybridBearing>(1e4),
              force.template operator()<ShortBearing>(1e4)) < 1e-7);
  CHECK(error(force.template operator()<HybridBearing>(1e-4),
              force.template operator()<LongBearing>(1e-4)) < 1e-7);
}

// eq:galerkin-center
TEST_CASE("Galerkin bearing: a centered journal has the exact damping") {
  const double kappa = GENERATE(0.25, 0.5, 2.0);
  const auto result =
      Galerkin::force_derivatives<double>({0, 0}, {0, 0}, 3.0, kappa);

  const double c = 3 * pi * (1 - 2 * kappa * std::tanh(0.5 / kappa));
  // Four axial functions fall short by 2e-12 for the longest bearing.
  CHECK(error(flat(result.velocity), {-c, 0, 0, -c}) < 1e-11);
  CHECK(error(flat(result.position), {0, -1.5 * c, 1.5 * c, 0}) <
        expected<Galerkin>.accuracy);
}

TEST_CASE("Galerkin bearing: contains the short and the long bearing") {
  const Vector<double> position{0.3, -0.5};
  const auto damping = [&]<class Bearing>(double kappa) {
    // Whirl with half the speed: at rest in the rotating frame.
    return flat(Bearing::template force_derivatives<double>(
                    position, {0.5, 0.3}, 2.0, kappa)
                    .velocity);
  };

  // Exact for L/D -> 0, up to terms of the order 1 / kappa^2.
  CHECK(error(damping.template operator()<Galerkin>(1e4),
              damping.template operator()<ShortBearing>(1e4)) < 1e-7);
  // For L/D -> infinity four polynomials fall short of the constant pressure
  // by 1 / ((M + 1) (2 M + 1)).
  auto limit = damping.template operator()<LongBearing>(1e-4);
  std::ranges::transform(limit, limit.begin(),
                         [](double x) { return x * (1 - 1.0 / 45); });
  CHECK(error(damping.template operator()<Galerkin>(1e-4), limit) < 1e-6);
}

TEMPLATE_TEST_CASE("bearings: the force is finite when leaving the wall", "",
                   ShortBearing, LongBearing, HybridBearing) {
  const auto force =
      TestType::template force<double>({1, 0}, {-0.5, 0}, 0.0, 0.5);
  CHECK_THAT(force[0], WithinRel(0.5 * expected<TestType>.wall, 1e-14));
  CHECK_THAT(force[1], WithinAbs(0.0, 1e-15));
}

TEMPLATE_TEST_CASE("bearings: outside the bearing the force is not a number",
                   "", ShortBearing, LongBearing, HybridBearing, Galerkin) {
  const Vector<double> velocity =
      GENERATE(Vector<double>{0.5, 0.0}, Vector<double>{-0.5, 0.0});
  const auto force = TestType::force({1.01, 0.0}, velocity, 0.0, 0.5);
  CHECK(std::isnan(force[0]));
}
