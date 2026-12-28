// The short bearing (docs/theory/bearings/short.md).
#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>

#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include <autowhirl/bearings/short.hpp>
#include <autowhirl/dual.hpp>

#include "reference.hpp"

using autowhirl::Dual;
using autowhirl::bearings::ForceDerivatives;
using autowhirl::bearings::ShortBearing;
using autowhirl::bearings::Vector;
using Catch::Matchers::WithinAbs;
using Catch::Matchers::WithinRel;

namespace {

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

} // namespace

// 40-digit numerical integration, up to an eccentricity of 0.9999 and in all
// directions of the squeeze velocity (tools/make_reference_force.py).
TEST_CASE("short bearing: force and derivatives match the integrals") {
  for (const auto &row : read_reference<20>("short_bearing.csv")) {
    const auto &[x, y, vx, vy, speed, kappa, fx, fy, e00, e01, e10, e11, v00,
                 v01, v10, v11, s0, s1, k0, k1] = row;
    CAPTURE(x, y, vx, vy, speed, kappa);
    const Vector<double> position{x, y};
    const Vector<double> velocity{vx, vy};

    const auto force = ShortBearing::force(position, velocity, speed, kappa);
    const auto all =
        ShortBearing::force_derivatives(position, velocity, speed, kappa);

    // The accuracy that the page states for the functions.
    const double limit = std::hypot(x, y) < 0.995 ? 1e-11 : 3e-10;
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
TEST_CASE("short bearing: derivatives match dual numbers") {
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
  const auto dual = ShortBearing::force<D>(
      {D::variable(position[0], 0), D::variable(position[1], 1)},
      {D::variable(velocity[0], 2), D::variable(velocity[1], 3)},
      D::variable(speed, 4), D::variable(kappa, 5));
  const auto all =
      ShortBearing::force_derivatives(position, velocity, speed, kappa);

  for (const std::size_t i : {0uz, 1uz}) {
    const std::array<double, 6> derivatives{
        all.position[i][0], all.position[i][1], all.velocity[i][0],
        all.velocity[i][1], all.speed[i],       all.kappa[i]};
    // Differentiating the recurrence loses one more factor D of digits.
    CHECK(error(derivatives, dual[i].derivative) < 1e-9);
  }
}

// eq:short-bearing-zero-velocity is the mean of the limits from opposite
// directions.
TEST_CASE("short bearing: derivatives without squeeze velocity") {
  const Vector<double> position{0.3, -0.5};
  const double speed = 2.0;
  const double kappa = 0.5;
  // Whirl with half the speed.
  const Vector<double> velocity{-position[1], position[0]};
  const auto approach = [&](double step) {
    return ShortBearing::force_derivatives(
        position, {velocity[0] + step, velocity[1] + 2 * step}, speed, kappa);
  };

  const auto result =
      ShortBearing::force_derivatives(position, velocity, speed, kappa);
  const auto before = flat(approach(-1e-9).velocity);
  const auto after = flat(approach(1e-9).velocity);

  CHECK(result.force == Vector<double>{0.0, 0.0});
  std::array<double, 4> mean{};
  for (std::size_t i = 0; i < 4; ++i)
    mean[i] = 0.5 * (before[i] + after[i]);
  // The velocity of 1e-9 is a difference of numbers near 1.
  CHECK(error(flat(result.velocity), mean) < 1e-6);
}

TEST_CASE("short bearing: a centered journal at rest is damped") {
  const auto result =
      ShortBearing::force_derivatives<double>({0, 0}, {0, 0}, 3.0, 0.5);

  // eq:short-bearing-center with 4 kappa^2 = 1, and v = eps' - speed/2 S eps.
  constexpr double pi = std::numbers::pi;
  CHECK(error(flat(result.velocity), {-pi, 0, 0, -pi}) < 1e-15);
  CHECK(error(flat(result.position), {0, -1.5 * pi, 1.5 * pi, 0}) < 1e-15);
}

TEST_CASE("short bearing: the force is finite when leaving the wall") {
  // eps_n = 1 at eps = 1, the limits 8/15 and 0 of I_nn and I_nt.
  const auto force = ShortBearing::force<double>({1, 0}, {-0.5, 0}, 0.0, 0.5);
  CHECK_THAT(force[0], WithinRel(0.5 * 8.0 / 15.0, 1e-14));
  CHECK_THAT(force[1], WithinAbs(0.0, 1e-15));
}

TEST_CASE("short bearing: outside the bearing the force is not a number") {
  const Vector<double> velocity =
      GENERATE(Vector<double>{0.5, 0.0}, Vector<double>{-0.5, 0.0});
  const auto force = ShortBearing::force({1.01, 0.0}, velocity, 0.0, 0.5);
  CHECK(std::isnan(force[0]));
}
