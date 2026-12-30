// The symmetric rotor (docs/theory/rotors/symmetric.md).
#include <algorithm>
#include <array>
#include <cmath>
#include <span>

#include <catch2/catch_template_test_macros.hpp>
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include <autowhirl/auto/interface.hpp>
#include <autowhirl/dual.hpp>
#include <autowhirl/models.hpp>

#include "reference.hpp"

using autowhirl::Columns;
using autowhirl::Dual;
using autowhirl::bearings::HybridBearing;
using autowhirl::bearings::LongBearing;
using autowhirl::bearings::ShortBearing;
using Catch::Matchers::WithinAbs;
namespace models = autowhirl::models;

// Every model passes its derivatives to AUTO (JAC = 1).
TEMPLATE_TEST_CASE("models: derivatives match dual numbers", "", models::AB,
                   models::Symmetric<ShortBearing>,
                   models::SymmetricBalanced<ShortBearing>,
                   models::Symmetric<LongBearing>,
                   models::SymmetricContact<HybridBearing>,
                   models::SymmetricContactBalanced<HybridBearing>,
                   models::Misaligned<ShortBearing>,
                   models::MisalignedBalanced<LongBearing>,
                   models::MisalignedContact<HybridBearing>,
                   (models::MisalignedTilted<models::TiltedContact, true>)) {
  constexpr std::size_t ndim = TestType::ndim;
  constexpr std::size_t npar = TestType::npar;
  using D = Dual<ndim + npar>;
  constexpr std::array state{0.3, -0.2, -0.5, 0.4, 0.4,
                             0.5, -0.4, 0.3,  0.7, -0.6};
  // A rough surface, so that the contact force is large at this position.
  constexpr std::array parameters{2.7, 1.8, 0.2, 0.6, 30.0, 4.0, 0.3, 0.9, 2.1,
                                  0.2, 0.0, 0.0, 0.0, 0.0,  0.0, 0.0, 3.0};
  std::array<double, ndim> u{};
  std::array<double, npar> par{};
  std::copy_n(state.begin(), ndim, u.begin());
  std::copy_n(parameters.begin(), npar, par.begin());
  std::array<D, ndim> dual_u{};
  std::array<D, npar> dual_par{};
  for (std::size_t i = 0; i < ndim; ++i)
    dual_u[i] = D::variable(u[i], i);
  for (std::size_t i = 0; i < npar; ++i)
    dual_par[i] = D::variable(par[i], ndim + i);

  std::array<D, ndim> expected{};
  TestType::template rhs<D>(dual_u, dual_par, expected);
  std::array<double, ndim> f{};
  std::array<double, ndim * ndim> dfdu{};
  std::array<double, ndim * npar> dfdp{};
  TestType::derivatives(u, par, f, Columns<ndim, ndim>(dfdu.data()),
                        Columns<ndim, npar>(dfdp.data()));

  for (std::size_t i = 0; i < ndim; ++i) {
    CAPTURE(i);
    // Rounding of terms of order 1 to 100.
    CHECK_THAT(f[i], WithinAbs(expected[i].value, 1e-13));
    for (std::size_t j = 0; j < ndim; ++j)
      CHECK_THAT(dfdu[i + ndim * j],
                 WithinAbs(expected[i].derivative[j], 1e-12));
    for (std::size_t j = 0; j < npar; ++j)
      CHECK_THAT(dfdp[i + ndim * j],
                 WithinAbs(expected[i].derivative[ndim + j], 1e-12));
  }
}

// The equations behind the results of 2014, in random states with an
// eccentricity up to 0.95 (calculated with the code of 2014).
TEST_CASE("symmetric rotor: equations match those of 2014") {
  for (const auto &row : read_reference<58>("symmetric_2014_equations.csv")) {
    const std::span all(row);
    const auto reference = all.subspan<10>();
    CAPTURE(row[0], row[1], row[2], row[3]);
    std::array<double, 6> f{};
    std::array<double, 36> dfdu{};
    std::array<double, 24> dfdp{};

    models::Symmetric<ShortBearing>::derivatives(
        all.first<6>(), all.subspan<6, 4>(), f, Columns<6, 6>(dfdu.data()),
        Columns<6, 4>(dfdp.data()));

    const auto largest = std::ranges::max(
        reference, {}, [](double value) { return std::abs(value); });
    const double tolerance = 1e-10 * std::abs(largest);
    for (std::size_t i = 0; i < 6; ++i) {
      CHECK_THAT(f[i], WithinAbs(reference[i], tolerance));
      for (std::size_t j = 0; j < 6; ++j)
        CHECK_THAT(dfdu[i + 6 * j],
                   WithinAbs(reference[6 + 6 * i + j], tolerance));
      CHECK_THAT(dfdp[i], WithinAbs(reference[42 + i], tolerance));
    }
  }
}

// AUTO would accept a step to a state without a value.
TEST_CASE("AUTO interface: a journal outside the bearing has a huge rate") {
  using Adapter =
      autowhirl::auto07p::Adapter<models::SymmetricBalanced<ShortBearing>>;
  constexpr std::array u{1.01, 0.1, 0.0, 0.0};
  constexpr std::array par{2.0, 1.0, 0.0, 0.5};
  std::array<double, 4> f{};
  std::array<double, 16> dfdu{};
  std::array<double, 16> dfdp{};

  Adapter::func(4, u.data(), nullptr, par.data(), 2, f.data(), dfdu.data(),
                dfdp.data());

  CHECK(std::ranges::max(f) > 1e20);
  const auto is_finite = [](double value) { return std::isfinite(value); };
  CHECK(std::ranges::all_of(f, is_finite));
  CHECK(std::ranges::all_of(dfdu, is_finite));
  CHECK(std::ranges::all_of(dfdp, is_finite));
}
