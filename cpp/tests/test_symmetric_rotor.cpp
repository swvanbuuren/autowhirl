// The symmetric rotor (docs/theory/rotor-symmetric.md).
#include <algorithm>
#include <array>
#include <cmath>
#include <span>

#include <catch2/catch_template_test_macros.hpp>
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include <autowhirl/dual.hpp>
#include <autowhirl/models/ab.hpp>
#include <autowhirl/rotors/symmetric.hpp>

#include "reference.hpp"

using autowhirl::Columns;
using autowhirl::Dual;
using autowhirl::models::AB;
using autowhirl::rotors::SymmetricShort;
using autowhirl::rotors::SymmetricShortBalanced;
using Catch::Matchers::WithinAbs;

// Every model passes its derivatives to AUTO (JAC = 1).
TEMPLATE_TEST_CASE("models: derivatives match dual numbers", "", AB,
                   SymmetricShort, SymmetricShortBalanced) {
  constexpr std::size_t ndim = TestType::ndim;
  constexpr std::size_t npar = TestType::npar;
  using D = Dual<ndim + npar>;
  constexpr std::array state{0.3, -0.2, -0.5, 0.4, 0.8, 0.5};
  constexpr std::array parameters{2.7, 1.8, 0.2, 0.6};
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
// eccentricity up to 0.95 (tools/extract_reference_equations.py).
TEST_CASE("symmetric rotor: equations match those of 2014") {
  for (const auto &row : read_reference<58>("symmetric_2014_equations.csv")) {
    const std::span all(row);
    const auto reference = all.subspan<10>();
    CAPTURE(row[0], row[1], row[2], row[3]);
    std::array<double, 6> f{};
    std::array<double, 36> dfdu{};
    std::array<double, 24> dfdp{};

    SymmetricShort::derivatives(all.first<6>(), all.subspan<6, 4>(), f,
                                Columns<6, 6>(dfdu.data()),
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
