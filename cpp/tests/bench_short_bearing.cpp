// Time of the short-bearing kernels; run with `mise run bench`.
#include <array>
#include <cmath>

#include <catch2/benchmark/catch_benchmark.hpp>
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>

#include <autowhirl/rotors/symmetric.hpp>

using autowhirl::bearings::ForceDerivatives;
using autowhirl::bearings::ShortBearing;
using autowhirl::bearings::Vector;

namespace {

// The J-th derivative of g(s), written as on the theory page.
double plain_series(double s, int j) {
  double sum = 0.0;
  for (int k = j; k < 16 + j; ++k) {
    double term = std::pow(-1.0, k) * std::pow(s, k - j) / (2 * k + 1);
    for (int i = k - j + 1; i <= k; ++i)
      term *= i;
    sum += term;
  }
  return sum;
}

using Integrals = std::array<std::array<double, 3>, 2>;

// {{I_nn, I_nt, I_tt}, {I_nnn, I_nnt, I_ntt}}, written as on the theory page.
Integrals plain_integrals(double n, double t) {
  const double d = 1 - n * n - t * t;
  const double s = d / (n * n);
  if (n > 0 && s < 0.1) {
    const double q = 1 + s;
    std::array<double, 4> g{};
    for (int j = 0; j < 4; ++j)
      g[static_cast<std::size_t>(j)] = plain_series(s, j);
    const double r = t * t / (n * n);
    const double c3 = 4 / std::pow(n, 3);
    const double c4 = 4 / std::pow(n, 4);
    return {
        {{c3 * (g[0] + 5 * q * g[1] + 2 * q * q * g[2]),
          t * c4 * (3 * g[1] + 2 * q * g[2]), -c3 * (g[1] - 2 * r * g[2])},
         {-c4 * (3 * g[0] + 27 * q * g[1] + 24 * q * q * g[2] +
                 4 * std::pow(q, 3) * g[3]),
          -8 * t / std::pow(n, 5) *
              (6 * g[1] + 9 * q * g[2] + 2 * q * q * g[3]),
          c4 * (3 * g[1] + 2 * q * g[2] - 2 * r * (5 * g[2] + 2 * q * g[3]))}}};
  }
  const double i = 2 / std::sqrt(d) * std::atan2(std::sqrt(d), n);
  const double b = 1 - t * t;
  const double c = 2 * n / b;
  const double i_n = (n * i - 2) / d;
  const double i_t = t * (i - c) / d;
  const double nn = (i + 3 * n * i_n) / d;
  const double nt = (n * i_t + 2 * t * i_n) / d;
  const double tt = (i - c + 3 * t * i_t - 2 * t * t * c / b) / d;
  return {{{nn, nt, tt},
           {(4 * i_n + 5 * n * nn) / d, (i_t + 3 * n * nt + 2 * t * nn) / d,
            (2 * i_n + n * tt + 4 * t * nt) / d}}};
}

// The same equations as the kernel, with loops over matrices and series.
ForceDerivatives<double> plain(const Vector<double> &position,
                               const Vector<double> &velocity, double speed,
                               double kappa) {
  const Vector<double> v{velocity[0] + speed / 2 * position[1],
                         velocity[1] - speed / 2 * position[0]};
  const double size = std::hypot(v[0], v[1]);
  // Columns n and t of Q.
  const std::array<std::array<double, 2>, 2> q{
      {{-v[0] / size, v[1] / size}, {-v[1] / size, -v[0] / size}}};
  const auto i = plain_integrals(position[0] * q[0][0] + position[1] * q[1][0],
                                 position[0] * q[0][1] + position[1] * q[1][1]);
  const double scale = 1 / (4 * kappa * kappa);
  ForceDerivatives<double> result{};
  autowhirl::bearings::Matrix<double> by_position{};
  for (std::size_t row = 0; row < 2; ++row) {
    result.force[row] =
        scale * size * (i[0][0] * q[row][0] + i[0][1] * q[row][1]);
    result.kappa[row] = -2 / kappa * result.force[row];
    for (std::size_t col = 0; col < 2; ++col)
      for (std::size_t a = 0; a < 2; ++a)
        for (std::size_t b = 0; b < 2; ++b) {
          result.velocity[row][col] -=
              scale * q[row][a] * i[0][a + b] * q[col][b];
          by_position[row][col] +=
              scale * size * q[row][a] * i[1][a + b] * q[col][b];
        }
  }
  const std::array<std::array<double, 2>, 2> s{{{0, -1}, {1, 0}}};
  for (std::size_t row = 0; row < 2; ++row)
    for (std::size_t a = 0; a < 2; ++a)
      for (std::size_t col = 0; col < 2; ++col) {
        const double term = result.velocity[row][a] * s[a][col];
        by_position[row][col] -= speed / 2 * term;
        result.speed[row] -= term * position[col] / 2;
      }
  result.position = by_position;
  return result;
}

} // namespace

TEST_CASE("bench: short bearing", "[.benchmark]") {
  // Towards the wall (recurrence) and away from it (series).
  const auto [name, sign] = GENERATE(
      table<const char *, double>({{"recurrence", 1}, {"series", -1}}));
  // At this eccentricity of 0.98, s = 0.04 is below the switch at 0.1.
  const Vector<double> position{0.588, -0.784};
  const Vector<double> velocity{sign * 0.6, sign * -0.8};
  const double speed = 0.1;
  const double kappa = 0.5;

  // The comparison is fair only if both calculate the same.
  const auto kernel =
      ShortBearing::force_derivatives(position, velocity, speed, kappa);
  const auto loops = plain(position, velocity, speed, kappa);
  REQUIRE(std::abs(kernel.position[1][1] / loops.position[1][1] - 1) < 1e-9);

  BENCHMARK(std::string(name) + ": force") {
    return ShortBearing::force(position, velocity, speed, kappa);
  };
  BENCHMARK(std::string(name) + ": force and derivatives") {
    return ShortBearing::force_derivatives(position, velocity, speed, kappa);
  };
  BENCHMARK(std::string(name) + ": force and derivatives, plain loops") {
    return plain(position, velocity, speed, kappa);
  };
}
