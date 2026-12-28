// Asperity contact (docs/theory/bearings/contact.md).
#include <array>
#include <cmath>
#include <numbers>

#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include <autowhirl/contact/asperity.hpp>
#include <autowhirl/dual.hpp>

using autowhirl::Dual;
using autowhirl::bearings::Vector;
using autowhirl::contact::AsperityContact;
using Catch::Matchers::WithinAbs;
using Catch::Matchers::WithinRel;

// eq:contact-pressure with eq:contact-fit, integrated with so many equal steps
// that only rounding is left.
TEST_CASE("contact: the force is the integral of the pressure") {
  const double eccentricity = GENERATE(0.3, 0.94, 0.99, 1.0);
  const double clearance = GENERATE(20.0, 200.0);
  constexpr int steps = 20000;
  double expected = 0.0;
  for (int i = 0; i < steps; ++i) {
    const double cosine = std::cos(2.0 * std::numbers::pi * i / steps);
    const double film = 1.0 + eccentricity * cosine;
    expected += 30.0 * 3.851 * std::erfc(0.478 * clearance * film + 1.123) *
                cosine * 6.0 * std::numbers::pi / steps;
  }

  const auto force = AsperityContact::force<double>(
      {0.0, -eccentricity}, std::array{30.0, clearance, 0.0});

  // The page states an error of 1e-6 where the force is not negligible.
  CHECK_THAT(force[1], WithinRel(-expected, 1e-6) || WithinAbs(0.0, 1e-6));
  CHECK(force[0] == 0.0);
}

TEST_CASE("contact: derivatives match dual numbers") {
  const double scale = GENERATE(0.5, 1.0);
  const Vector<double> position{0.57 * scale, -0.76 * scale};
  const std::array parameters{30.0, 12.0, 0.15};
  using D = Dual<5>;
  const std::array dual_parameters{D::variable(parameters[0], 2),
                                   D::variable(parameters[1], 3),
                                   D::variable(parameters[2], 4)};
  const auto expected = AsperityContact::force<D>(
      {D::variable(position[0], 0), D::variable(position[1], 1)},
      dual_parameters);

  const auto result = AsperityContact::force_derivatives(position, parameters);

  for (const std::size_t i : {0uz, 1uz}) {
    CHECK_THAT(result.force[i], WithinRel(expected[i].value, 1e-13));
    const std::array derivatives{result.position[i][0], result.position[i][1],
                                 result.parameters[i][0],
                                 result.parameters[i][1], result.friction[i]};
    for (std::size_t j = 0; j < 5; ++j)
      CHECK_THAT(derivatives[j], WithinRel(expected[i].derivative[j], 1e-12));
  }
}

TEST_CASE("contact: friction opposes the rotation at the point of contact") {
  // The journal touches at the bottom, where a positive speed moves its
  // surface in the positive x-direction.
  const auto force =
      AsperityContact::force<double>({0.0, -1.0}, std::array{30.0, 50.0, 0.15});
  CHECK_THAT(force[0], WithinRel(-0.15 * force[1], 1e-14));
  CHECK(force[1] > 0.0);
}

TEST_CASE("contact: a centered journal has a regular stiffness") {
  const auto result = AsperityContact::force_derivatives(
      {0.0, 0.0}, std::array{30.0, 2.0, 0.0});
  CHECK(result.force == Vector<double>{0.0, 0.0});
  // Isotropic, and equal to that at a small eccentricity.
  const auto force =
      AsperityContact::force<double>({1e-6, 0.0}, std::array{30.0, 2.0, 0.0});
  CHECK_THAT(result.position[0][0], WithinRel(force[0] / 1e-6, 1e-5));
  CHECK(result.position[1][1] == result.position[0][0]);
}
