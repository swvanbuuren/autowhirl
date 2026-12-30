// The integration in time. Labels: docs/numerics/integration.md.
#include <array>
#include <cmath>
#include <numbers>
#include <span>

#include <catch2/catch_test_macros.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include <autowhirl/columns.hpp>
#include <autowhirl/integrate.hpp>
#include <autowhirl/models.hpp>

using Catch::Matchers::WithinAbs;

namespace {

// The system of Lorenz with parameters 10, 28 and 8/3.
struct Lorenz {
  static constexpr std::size_t ndim = 3;
  static constexpr std::size_t npar = 3;
  static constexpr std::size_t rotor_states = 3;

  template <class T>
  static void rhs(std::span<const T, 3> u, std::span<const T, 3> par,
                  std::span<T, 3> f) {
    f[0] = par[0] * (u[1] - u[0]);
    f[1] = u[0] * (par[1] - u[2]) - u[1];
    f[2] = u[0] * u[1] - par[2] * u[2];
  }

  static void derivatives(std::span<const double, 3> u,
                          std::span<const double, 3> par,
                          std::span<double, 3> f, autowhirl::Columns<3, 3> dfdu,
                          autowhirl::Columns<3, 3>) {
    rhs<double>(u, par, f);
    dfdu[0, 0] = -par[0];
    dfdu[0, 1] = par[0];
    dfdu[1, 0] = par[1] - u[2];
    dfdu[1, 1] = -1.0;
    dfdu[1, 2] = -u[0];
    dfdu[2, 0] = u[1];
    dfdu[2, 1] = u[0];
    dfdu[2, 2] = -par[2];
  }

  static std::array<double, 1> measures(std::span<const double, 3> u,
                                        std::span<const double, npar>) {
    return {std::abs(u[0])};
  }
};

// Distance to the exact solution of x'' = -x after one period.
double oscillator_error(double tolerance) {
  std::array<double, 2> u{1.0, 0.0};
  double step = 1e-3;
  const auto rhs = [](const std::array<double, 2> &x) {
    return std::array{x[1], -x[0]};
  };
  REQUIRE(autowhirl::integration::advance(
      rhs, u, step, 2.0 * std::numbers::pi, tolerance,
      [](const auto &, double) { return true; }));
  return std::hypot(u[0] - 1.0, u[1]);
}

} // namespace

TEST_CASE("integration: the error follows the tolerance") {
  const double coarse = oscillator_error(1e-6);
  const double fine = oscillator_error(1e-10);

  CHECK(coarse < 1e-5);
  // With the step size as tolerance^(1/5), an error of order 5 falls by 1e4.
  // The first steps, which grow from a small one, change this somewhat.
  CHECK(coarse / fine > 3e3);
  CHECK(coarse / fine < 3e4);
}

TEST_CASE("integration: the Lorenz attractor has its published exponent") {
  const auto intervals = autowhirl::integrate<Lorenz>(
      {1.0, 1.0, 1.0}, std::array{10.0, 28.0, 8.0 / 3.0},
      {.interval = 1.0, .skipped = 100, .recorded = 20'000, .tolerance = 1e-8});
  REQUIRE(intervals.size() == 20'000);
  double sum = 0.0;
  for (const auto &interval : intervals)
    sum += interval.growth;
  // Sprott: 0.906. The average over this time varies by 0.002 between starts.
  CHECK_THAT(sum / 20'000, WithinAbs(0.906, 0.006));
}

TEST_CASE("integration: a journal thrown at the wall stays in the bearing") {
  using Rotor = autowhirl::models::Symmetric<autowhirl::bearings::ShortBearing>;
  const auto revolutions = autowhirl::integrate<Rotor>(
      {0.9, 1e4, 0.0, 0.0, 0.0, 1.0}, std::array{5.0, 6.0, 0.4, 0.5},
      {.interval = 2.0 * std::numbers::pi / 5.0,
       .skipped = 0,
       .recorded = 3,
       .tolerance = 1e-6});
  REQUIRE(revolutions.size() == 3);
  CHECK(revolutions[0].maxima[0] > 0.99);
  CHECK(revolutions[0].maxima[0] < 1.0);
}

TEST_CASE("integration: it stops at the largest eccentricity ratio") {
  using Rotor = autowhirl::models::Symmetric<autowhirl::bearings::ShortBearing>;
  const auto revolutions = autowhirl::integrate<Rotor>(
      {0.9, 1e4, 0.0, 0.0, 0.0, 1.0}, std::array{5.0, 6.0, 0.4, 0.5},
      {.interval = 2.0 * std::numbers::pi / 5.0,
       .skipped = 0,
       .recorded = 3,
       .tolerance = 1e-6,
       .limit = 0.99});
  CHECK(revolutions.empty());
}
