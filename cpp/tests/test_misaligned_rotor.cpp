// The rotor that tilts (docs/theory/rotors/misaligned.md). Its derivatives are
// checked with those of the other models in test_symmetric_rotor.cpp.
#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>
#include <span>

#include <catch2/catch_test_macros.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include <autowhirl/models.hpp>

#include "reference.hpp"

using autowhirl::Columns;
using autowhirl::bearings::HybridBearing;
using autowhirl::bearings::ShortBearing;
using Catch::Matchers::WithinAbs;
namespace models = autowhirl::models;

// The equations behind the results of 2014, in random states. They were
// calculated with the code of 2014 after one correction: it had exchanged sine
// and cosine in the unbalance of the conical motion, which then turned against
// the rotation. The next test checks that direction.
TEST_CASE("misaligned rotor: equations match those of 2014") {
  for (const auto &row : read_reference<137>("misaligned_2014_equations.csv")) {
    const std::span all(row);
    const auto reference = all.subspan<17>();
    CAPTURE(row[0], row[2], row[4], row[6]);
    std::array<double, 10> par{};
    std::ranges::copy(all.subspan<10, 4>(), par.begin());
    std::ranges::copy(all.subspan<14, 3>(), par.begin() + 7);
    std::array<double, 10> f{};
    std::array<double, 100> dfdu{};
    std::array<double, 100> dfdp{};

    models::Misaligned<ShortBearing>::derivatives(all.first<10>(), par, f,
                                                  Columns<10, 10>(dfdu.data()),
                                                  Columns<10, 10>(dfdp.data()));

    const auto largest = std::ranges::max(
        reference, {}, [](double value) { return std::abs(value); });
    const double tolerance = 1e-10 * std::abs(largest);
    for (std::size_t i = 0; i < 10; ++i) {
      CHECK_THAT(f[i], WithinAbs(reference[i], tolerance));
      for (std::size_t j = 0; j < 10; ++j)
        CHECK_THAT(dfdu[i + 10 * j],
                   WithinAbs(reference[10 + 10 * i + j], tolerance));
      CHECK_THAT(dfdp[i], WithinAbs(reference[110 + i], tolerance));
    }
  }
}

// A couple unbalance (angle pi) pushes the journals in opposite directions,
// which turn from x to y as the rotor does.
TEST_CASE("misaligned rotor: a couple unbalance turns with the rotor") {
  constexpr double g = 2.0;
  constexpr double speed = 3.0;
  constexpr double unbalance = 0.1;
  constexpr std::array par{speed, 1.0, unbalance,        0.5, 0.0,
                           0.0,   0.0, std::numbers::pi, g,   0.0};
  constexpr double push = g * speed * speed * unbalance;
  std::array<double, 10> f{};

  // Centered journals at rest, for which the bearings give no force.
  models::Misaligned<ShortBearing>::rhs<double>(
      std::array{0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0}, par, f);
  CHECK_THAT(f[1], WithinAbs(push, 1e-14));
  CHECK_THAT(f[5], WithinAbs(-push, 1e-14));

  // A quarter of a revolution later; the load acts as well.
  models::Misaligned<ShortBearing>::rhs<double>(
      std::array{0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0}, par, f);
  CHECK_THAT(f[3], WithinAbs(push - 1.0, 1e-14));
  CHECK_THAT(f[7], WithinAbs(-push - 1.0, 1e-14));
}

// Also with contact, which the code of 2014 did not have.
TEST_CASE("misaligned rotor: moves as the symmetric one if both journals do") {
  constexpr std::array u{0.3, -0.2, -0.7, 0.4, 0.8, 0.6};
  constexpr std::array u_twice{0.3,  -0.2, -0.7, 0.4, 0.3,
                               -0.2, -0.7, 0.4,  0.8, 0.6};
  constexpr std::array par{2.7, 1.8, 0.2, 0.6, 30.0, 10.0, 0.3};
  constexpr std::array par_tilt{2.7,  1.8, 0.2, 0.6, 30.0,
                                10.0, 0.3, 0.0, 2.1, 0.1};
  std::array<double, 6> expected{};
  std::array<double, 10> f{};

  models::SymmetricContact<HybridBearing>::rhs<double>(u, par, expected);
  models::MisalignedContact<HybridBearing>::rhs<double>(u_twice, par_tilt, f);

  for (std::size_t i = 0; i < 4; ++i) {
    CHECK_THAT(f[i], WithinAbs(expected[i], 1e-13));
    CHECK_THAT(f[i + 4], WithinAbs(expected[i], 1e-13));
  }
}

// The film of a tilted journal: docs/theory/rotors/misaligned.md, "Tilt within
// a bearing".
namespace {

using Tilted = models::MisalignedTilted<models::TiltedContact, false>;

constexpr std::array<double, Tilted::npar> tilted_parameters(double span) {
  std::array<double, Tilted::npar> par{2.7,  1.8, 0.0, 0.5, 30.0,
                                       10.0, 0.3, 0.0, 2.1, 0.1};
  par.back() = span;
  return par;
}

} // namespace

TEST_CASE("tilted journals: far apart they are parallel to their bearings") {
  // At rest: the aligned bearing has other boundaries for a moving journal.
  constexpr std::array u{0.3, 0.0, -0.2, 0.0, -0.1, 0.0, 0.35, 0.0};
  constexpr auto par = tilted_parameters(1e9);
  std::array<double, 8> expected{};
  std::array<double, 8> f{};

  models::MisalignedContactBalanced<models::Galerkin>::rhs<double>(
      u, std::span(par).first<10>(), expected);
  Tilted::rhs<double>(u, par, f);

  // The error of 16 harmonics and the tilt of 1e-9.
  for (std::size_t i = 0; i < 8; ++i)
    CHECK_THAT(f[i], WithinAbs(expected[i], 1e-7));
}

TEST_CASE("tilted journals: exchanging the bearings exchanges the motions") {
  constexpr std::array u{0.3, -0.2, -0.7, 0.4, -0.4, 0.5, 0.2, -0.3};
  std::array<double, 8> exchanged{};
  std::ranges::rotate_copy(u, u.begin() + 4, exchanged.begin());
  constexpr auto par = tilted_parameters(3.0);
  std::array<double, 8> f{};
  std::array<double, 8> f_exchanged{};

  Tilted::rhs<double>(u, par, f);
  Tilted::rhs<double>(exchanged, par, f_exchanged);

  for (std::size_t i = 0; i < 8; ++i)
    CHECK_THAT(f_exchanged[i], WithinAbs(f[(i + 4) % 8], 1e-11));
}

TEST_CASE("tilted journals: the eccentricity is that at the closest end") {
  // The first journal changes by (0.2, 0) over its bearing, and so the second.
  constexpr std::array u{0.6, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0};
  const auto [largest, first, second] =
      Tilted::measures(u, tilted_parameters(3.0));
  CHECK_THAT(first, WithinAbs(0.7, 1e-15));
  CHECK_THAT(second, WithinAbs(0.1, 1e-15));
  CHECK(largest == first);
}

TEST_CASE("tilted journals: the start keeps the period that AUTO has set") {
  std::array<double, Tilted::ndim> u{};
  std::array<double, Tilted::npar> par{};
  par[10] = 6.0;
  Tilted::start(u, par);
  CHECK(par[10] == 6.0);
}
