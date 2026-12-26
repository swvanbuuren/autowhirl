// Checks of the "ab" demo model without AUTO.
#include <array>
#include <cmath>

#include <catch2/catch_test_macros.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include <autowhirl/models/ab.hpp>

using autowhirl::models::AB;
using Catch::Matchers::WithinAbs;

TEST_CASE("ab: the start point is a steady state") {
  std::array<double, AB::ndim> u{};
  std::array<double, AB::npar> par{};
  AB::start(u, par);

  std::array<double, AB::ndim> f{};
  AB::rhs<double>(u, par, f);

  CHECK(f == std::array{0.0, 0.0});
}

TEST_CASE("ab: a point on the analytical branch is a steady state") {
  // Parametrised by u1: u2 = B u1 / (1 + beta), D = u1 exp(-u2) / (1 - u1).
  constexpr double b = 14.0;
  constexpr double beta = 1.5;
  constexpr double u1 = 0.4;
  constexpr double u2 = b * u1 / (1.0 + beta);
  const double d = u1 * std::exp(-u2) / (1.0 - u1);

  std::array<double, AB::ndim> f{};
  AB::rhs<double>(std::array{u1, u2}, std::array{d, b, beta}, f);

  // The terms are of order 1 to 10, so this is rounding error.
  CHECK_THAT(f[0], WithinAbs(0.0, 1e-14));
  CHECK_THAT(f[1], WithinAbs(0.0, 1e-14));
}
