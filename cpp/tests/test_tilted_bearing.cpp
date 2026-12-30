// The film and the contact of a tilted journal
// (docs/theory/bearings/galerkin-tilted.md).
#include <algorithm>
#include <array>
#include <cmath>
#include <span>

#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>

#include <autowhirl/bearings/galerkin.hpp>
#include <autowhirl/bearings/tilted.hpp>
#include <autowhirl/contact/tilted.hpp>
#include <autowhirl/dual.hpp>

#include "reference.hpp"

using autowhirl::Dual;
using autowhirl::bearings::AxisMotion;
using autowhirl::bearings::ForceMoment;
using autowhirl::bearings::ForceMomentMatrix;
using autowhirl::bearings::GalerkinBearing;
using autowhirl::bearings::TiltedGalerkinBearing;
using autowhirl::bearings::Vector;
using autowhirl::contact::AsperityContact;
using autowhirl::contact::TiltedContact;

namespace {

// The size of tools/make_reference_tilted.py.
using Tilted = TiltedGalerkinBearing<16, 8, 8>;

constexpr double kappa = 0.5;

// Those of tests/tilted.py. In the last one two sections have four zeros.
constexpr AxisMotion<double> oblique{
    {0.55, 0.3}, {0.1, -0.25}, {0.4, -0.8}, {0.2, 0.15}};
constexpr AxisMotion<double> four_zeros{
    {0.6, 0.0}, {0.194, 0.0485}, {-0.0326, -0.0239}, {0.1585, 0.1219}};

// The largest difference, relative to the largest expected value.
double error(std::span<const double> values, std::span<const double> expected) {
  REQUIRE(values.size() == expected.size());
  double difference = 0.0;
  double size = 0.0;
  for (std::size_t i = 0; i < values.size(); ++i) {
    difference = std::max(difference, std::abs(values[i] - expected[i]));
    size = std::max(size, std::abs(expected[i]));
  }
  return difference / size;
}

std::array<double, 8> flat(const ForceMomentMatrix &m) {
  return {m[0][0], m[0][1], m[1][0], m[1][1],
          m[2][0], m[2][1], m[3][0], m[3][1]};
}

} // namespace

TEST_CASE("tilted bearing: force and moment match the Python theory") {
  for (const auto &row : read_reference<14>("tilted_bearing.csv")) {
    const auto &[x, y, tilt_x, tilt_y, vx, vy, turn_x, turn_y, speed, slender,
                 fx, fy, mx, my] = row;
    CAPTURE(x, y, tilt_x, tilt_y, vx, vy, turn_x, turn_y, speed, slender);
    const AxisMotion<double> motion{
        {x, y}, {tilt_x, tilt_y}, {vx, vy}, {turn_x, turn_y}};

    const auto force = Tilted::force(motion, speed, slender);
    const auto all = Tilted::force_derivatives(motion, speed, slender);

    // Rounding, multiplied by the condition of the system close to the wall.
    CHECK(error(force, std::array{fx, fy, mx, my}) < 1e-11);
    CHECK(error(all.force, std::array{fx, fy, mx, my}) < 1e-11);
  }
}

// eq:tilted-adjoint and eq:tilted-turn against the derivatives of the
// implemented force, through the search for the boundaries.
TEST_CASE("tilted bearing: derivatives match dual numbers") {
  const auto motion = GENERATE(oblique, four_zeros);
  const double speed = 1.7;
  using D = Dual<10>;
  const auto variables = [](const Vector<double> &a, std::size_t first) {
    return Vector<D>{D::variable(a[0], first), D::variable(a[1], first + 1)};
  };
  // The velocities that give the squeeze velocities above.
  const auto &[x, y] = motion.position;
  const auto &[tilt_x, tilt_y] = motion.tilt;
  const Vector<double> velocity{motion.velocity[0] - 0.5 * speed * y,
                                motion.velocity[1] + 0.5 * speed * x};
  const Vector<double> turn{motion.turn[0] - 0.5 * speed * tilt_y,
                            motion.turn[1] + 0.5 * speed * tilt_x};

  const auto expected = Tilted::force<D>(
      {variables(motion.position, 0), variables(motion.tilt, 2),
       variables(velocity, 4), variables(turn, 6)},
      D::variable(speed, 8), D::variable(kappa, 9));
  const auto all = Tilted::force_derivatives(
      {motion.position, motion.tilt, velocity, turn}, speed, kappa);

  for (std::size_t row = 0; row < 4; ++row) {
    CAPTURE(row);
    const std::array derivatives{all.position[row][0], all.position[row][1],
                                 all.tilt[row][0],     all.tilt[row][1],
                                 all.velocity[row][0], all.velocity[row][1],
                                 all.turn[row][0],     all.turn[row][1],
                                 all.speed[row],       all.kappa[row]};
    CHECK(error(derivatives, expected[row].derivative) < 1e-11);
  }
}

TEST_CASE("tilted bearing: without tilt it is the aligned bearing") {
  const Vector<double> position{0.48, -0.64};
  const double speed = 1.3;

  // Eight axial functions contain the four even ones of the aligned bearing.
  const auto result = TiltedGalerkinBearing<24, 8, 6>::force_derivatives(
      {position, {}, {}, {}}, speed, kappa);
  const auto aligned = GalerkinBearing<24, 4>::force_derivatives<double>(
      position, {}, speed, kappa);

  CHECK(error(result.force, std::array{aligned.force[0], aligned.force[1], 0.0,
                                       0.0}) < 1e-12);
  CHECK(error(result.kappa, std::array{aligned.kappa[0], aligned.kappa[1], 0.0,
                                       0.0}) < 1e-12);
}

// The mean of the limits from opposite directions.
TEST_CASE("tilted bearing: derivatives without squeeze velocity") {
  const double speed = 2.0;
  const auto approach = [&](double step) {
    // Both ends whirl with half the speed.
    const auto &[x, y] = oblique.position;
    const auto &[tilt_x, tilt_y] = oblique.tilt;
    return Tilted::force_derivatives({oblique.position,
                                      oblique.tilt,
                                      {-y + step, x + 2.0 * step},
                                      {-tilt_y - step, tilt_x + 0.5 * step}},
                                     speed, kappa);
  };

  const auto result = approach(0.0);
  const auto before = approach(-1e-9);
  const auto after = approach(1e-9);

  CHECK(result.force == ForceMoment<double>{});
  for (const auto matrix :
       {&autowhirl::bearings::ForceMomentDerivatives::velocity,
        &autowhirl::bearings::ForceMomentDerivatives::turn,
        &autowhirl::bearings::ForceMomentDerivatives::position,
        &autowhirl::bearings::ForceMomentDerivatives::tilt}) {
    auto mean = flat(before.*matrix);
    for (std::size_t i = 0; i < 8; ++i)
      mean[i] = 0.5 * (mean[i] + flat(after.*matrix)[i]);
    // The velocity of 1e-9 is a difference of numbers near 1.
    CHECK(error(flat(result.*matrix), mean) < 1e-6);
  }
}

// Its frame has no direction, and eq:tilted-turn has the form 0 / 0.
TEST_CASE("tilted bearing: a centered journal has regular derivatives") {
  auto motion = oblique;
  const auto derivatives = [&](const Vector<double> &position) {
    motion.position = position;
    return flat(Tilted::force_derivatives(motion, 0.0, kappa).position);
  };

  // The derivatives change in proportion to the distance.
  CHECK(error(derivatives({0.0, 0.0}), derivatives({-3e-7, 4e-7})) < 1e-5);
}

TEST_CASE("tilted contact: it is the integral over the length") {
  const Vector<double> position{0.57, -0.76};
  const Vector<double> tilt{0.06, -0.08};
  const std::array parameters{30.0, 50.0, 0.15};
  constexpr int steps = 2000;
  ForceMoment<double> expected{};
  for (int i = 0; i < steps; ++i) {
    const double z = (i + 0.5) / steps - 0.5;
    const auto part = AsperityContact::force<double>(
        {position[0] + z * tilt[0], position[1] + z * tilt[1]}, parameters);
    for (std::size_t j = 0; j < 2; ++j) {
      expected[j] += part[j] / steps;
      expected[j + 2] += z * part[j] / steps;
    }
  }

  const auto force =
      TiltedContact<8>::force<double>(position, tilt, parameters);

  // The error of the midpoint rule.
  CHECK(error(force, expected) < 1e-6);
}

TEST_CASE("tilted contact: derivatives match dual numbers") {
  const Vector<double> position{0.57, -0.76};
  const Vector<double> tilt{0.3, 0.1};
  const std::array parameters{30.0, 12.0, 0.15};
  using D = Dual<7>;
  const auto expected = TiltedContact<8>::force<D>(
      {D::variable(position[0], 0), D::variable(position[1], 1)},
      {D::variable(tilt[0], 2), D::variable(tilt[1], 3)},
      std::array{D::variable(parameters[0], 4), D::variable(parameters[1], 5),
                 D::variable(parameters[2], 6)});

  const auto result =
      TiltedContact<8>::force_derivatives(position, tilt, parameters);

  for (std::size_t row = 0; row < 4; ++row) {
    CHECK(std::abs(result.force[row] - expected[row].value) < 1e-12);
    const std::array derivatives{
        result.position[row][0],   result.position[row][1],
        result.tilt[row][0],       result.tilt[row][1],
        result.parameters[row][0], result.parameters[row][1],
        result.friction[row]};
    CHECK(error(derivatives, expected[row].derivative) < 1e-12);
  }
}
