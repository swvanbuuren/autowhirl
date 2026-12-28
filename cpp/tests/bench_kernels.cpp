// Time of the kernels; run with `mise run bench`.
#include <array>
#include <cmath>
#include <numbers>
#include <string>
#include <utility>

#include <catch2/benchmark/catch_benchmark.hpp>
#include <catch2/catch_template_test_macros.hpp>
#include <catch2/catch_test_macros.hpp>

#include <autowhirl/bearings/hybrid.hpp>
#include <autowhirl/bearings/long.hpp>
#include <autowhirl/bearings/short.hpp>
#include <autowhirl/contact/asperity.hpp>

using autowhirl::bearings::ForceDerivatives;
using autowhirl::bearings::HybridBearing;
using autowhirl::bearings::LongBearing;
using autowhirl::bearings::ShortBearing;
using autowhirl::bearings::Vector;
using autowhirl::contact::AsperityContact;

namespace {

using Matrix = autowhirl::bearings::Matrix<double>;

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
Integrals plain_short(double n, double t) {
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

// The same for H.
Integrals plain_long(double n, double t) {
  const double d = 1 - n * n - t * t;
  const double s = d / (n * n);
  if (n > 0 && s < 0.1) {
    const double q = 1 + s;
    double k = 0.0;
    double k1 = 0.0;
    for (int j = 0; j < 16; ++j) {
      k -= std::pow(-s, j) / (2 * j + 3);
      k1 += (j + 1) * std::pow(-s, j) / (2 * j + 5);
    }
    const double r = t * t / (n * n);
    return {{{2 / n * (1 + q * k), 2 * t / (n * n) * k,
              2 / n * (1 + s * k - 2 * r * (k + s * k1))},
             {-2 / (n * n) * (1 + 3 * q * k + 2 * q * q * k1),
              -4 * t / std::pow(n, 3) * (k + q * k1),
              2 / (n * n) * (k - 2 * r * k1)}}};
  }
  const double i = 2 / std::sqrt(d) * std::atan2(std::sqrt(d), n);
  const double b = 1 - t * t;
  return {{{(b * i - 2 * n) / d, t * (n * i - 2) / d,
            ((1 - n * n) * i - 2 * n * t * t / b) / d},
           {(3 * n * b * i - 2 * (2 + n * n - 2 * t * t)) / (d * d),
            t * ((1 + 2 * n * n - t * t) * i - 6 * n) / (d * d),
            (n * (1 - n * n + 2 * t * t) * i -
             2 * (1 - n * n + 2 * n * n * t * t - std::pow(t, 4)) / b) /
                (d * d)}}};
}

Matrix multiply(const Matrix &a, const Matrix &b) {
  Matrix result{};
  for (std::size_t i = 0; i < 2; ++i)
    for (std::size_t j = 0; j < 2; ++j)
      for (std::size_t k = 0; k < 2; ++k)
        result[i][j] += a[i][k] * b[k][j];
  return result;
}

Matrix transpose(const Matrix &a) {
  return {{{a[0][0], a[1][0]}, {a[0][1], a[1][1]}}};
}

// Force and derivatives at a constant pure squeeze velocity v.
struct Partials {
  Vector<double> force{};
  Matrix position{};
  Matrix velocity{};
};

// Columns n and t of the frame along v.
Matrix frame(const Vector<double> &v) {
  const double size = std::hypot(v[0], v[1]);
  return {{{-v[0] / size, v[1] / size}, {-v[1] / size, -v[0] / size}}};
}

// scale |v| Q (I_nn, I_nt), and its derivatives.
Partials from_integrals(double scale, const Vector<double> &position,
                        const Vector<double> &v,
                        Integrals (*integrals)(double, double)) {
  const double size = std::hypot(v[0], v[1]);
  const Matrix q = frame(v);
  const auto i = integrals(position[0] * q[0][0] + position[1] * q[1][0],
                           position[0] * q[0][1] + position[1] * q[1][1]);
  Partials result;
  Matrix second{};
  Matrix third{};
  for (std::size_t a = 0; a < 2; ++a)
    for (std::size_t b = 0; b < 2; ++b) {
      result.force[a] += scale * size * q[a][b] * i[0][b];
      second[a][b] = -scale * i[0][a + b];
      third[a][b] = scale * size * i[1][a + b];
    }
  result.velocity = multiply(multiply(q, second), transpose(q));
  result.position = multiply(multiply(q, third), transpose(q));
  return result;
}

template <class Bearing>
Partials partials(const Vector<double> &position, const Vector<double> &v,
                  double kappa);

template <>
Partials partials<ShortBearing>(const Vector<double> &position,
                                const Vector<double> &v, double kappa) {
  return from_integrals(1 / (4 * kappa * kappa), position, v, plain_short);
}

template <>
Partials partials<LongBearing>(const Vector<double> &position,
                               const Vector<double> &v, double) {
  const double along = position[0] * v[0] + position[1] * v[1];
  const double scale =
      2 + position[0] * position[0] + position[1] * position[1];
  Vector<double> w{};
  for (std::size_t i = 0; i < 2; ++i)
    w[i] = (2 * v[i] + along * position[i]) / scale;
  Partials result = from_integrals(3, position, w, plain_long);
  Matrix by_position{};
  Matrix by_velocity{};
  for (std::size_t i = 0; i < 2; ++i)
    for (std::size_t j = 0; j < 2; ++j) {
      by_position[i][j] =
          ((i == j ? along : 0) + position[i] * v[j] - 2 * w[i] * position[j]) /
          scale;
      by_velocity[i][j] =
          ((i == j ? 2 : 0) + position[i] * position[j]) / scale;
    }
  const Matrix chain = multiply(result.velocity, by_position);
  for (std::size_t i = 0; i < 2; ++i)
    for (std::size_t j = 0; j < 2; ++j)
      result.position[i][j] += chain[i][j];
  result.velocity = multiply(result.velocity, by_velocity);
  return result;
}

template <>
Partials partials<HybridBearing>(const Vector<double> &position,
                                 const Vector<double> &v, double kappa) {
  const double size = std::hypot(v[0], v[1]);
  const Matrix q = frame(v);
  const std::array parts{partials<ShortBearing>(position, v, kappa),
                         partials<LongBearing>(position, v, kappa)};
  std::array<Vector<double>, 2> impedance{};
  for (std::size_t x = 0; x < 2; ++x)
    for (std::size_t i = 0; i < 2; ++i)
      for (std::size_t j = 0; j < 2; ++j)
        impedance[x][i] += q[j][i] * parts[x].force[j] / size;
  Vector<double> w{};
  for (std::size_t i = 0; i < 2; ++i)
    w[i] = 1 / (1 / impedance[0][i] + 1 / impedance[1][i]);
  Matrix by_position{};
  Matrix by_velocity{{{0, w[1]}, {0, -w[0]}}};
  for (std::size_t x = 0; x < 2; ++x) {
    const Matrix f_e = multiply(transpose(q), parts[x].position);
    Matrix f_v = multiply(multiply(transpose(q), parts[x].velocity), q);
    f_v[0][1] -= impedance[x][1];
    f_v[1][1] += impedance[x][0];
    for (std::size_t i = 0; i < 2; ++i)
      for (std::size_t j = 0; j < 2; ++j) {
        const double weight = std::pow(w[i] / impedance[x][i], 2);
        by_position[i][j] += weight * f_e[i][j];
        by_velocity[i][j] += weight * f_v[i][j];
      }
  }
  Partials result;
  for (std::size_t i = 0; i < 2; ++i)
    for (std::size_t j = 0; j < 2; ++j)
      result.force[i] += size * q[i][j] * w[j];
  result.position = multiply(q, by_position);
  result.velocity = multiply(multiply(q, by_velocity), transpose(q));
  return result;
}

// The same equations as the kernel, with loops over matrices and series.
// Leaves out the derivative for kappa, which takes no time.
template <class Bearing>
ForceDerivatives<double> plain(const Vector<double> &position,
                               const Vector<double> &velocity, double speed,
                               double kappa) {
  const Vector<double> v{velocity[0] + speed / 2 * position[1],
                         velocity[1] - speed / 2 * position[0]};
  const auto [force, by_position, by_velocity] =
      partials<Bearing>(position, v, kappa);
  ForceDerivatives<double> result{.force = force,
                                  .position = by_position,
                                  .velocity = by_velocity,
                                  .speed = {},
                                  .kappa = {}};
  const Matrix turned = multiply(by_velocity, {{{0, -1}, {1, 0}}});
  for (std::size_t row = 0; row < 2; ++row)
    for (std::size_t col = 0; col < 2; ++col) {
      result.position[row][col] -= speed / 2 * turned[row][col];
      result.speed[row] -= turned[row][col] * position[col] / 2;
    }
  return result;
}

// The contact force with the nodes calculated in a loop.
Vector<double> plain_contact(const Vector<double> &position,
                             const std::array<double, 3> &par) {
  constexpr int intervals = 64;
  const double eccentricity = std::hypot(position[0], position[1]);
  double sum = 0.0;
  for (int j = 0; j < intervals; ++j) {
    const double phi = 2 * std::numbers::pi * j / intervals;
    const double theta = std::numbers::pi + phi - 0.7 * std::sin(phi);
    const double x =
        0.478 * par[1] * (1 + eccentricity * std::cos(theta)) + 1.123;
    sum += (1 - 0.7 * std::cos(phi)) * std::exp(-x * x) *
           std::pow(std::sin(theta), 2);
  }
  const double k = 4 * std::sqrt(std::numbers::pi) / intervals * 3.851 * 0.478 *
                   par[1] * sum;
  const double factor = -3 * par[0] * k;
  return {factor * (position[0] - par[2] * position[1]),
          factor * (position[1] + par[2] * position[0])};
}

} // namespace

TEMPLATE_TEST_CASE("bench: bearings", "[.benchmark]", ShortBearing, LongBearing,
                   HybridBearing) {
  const Vector<double> position{0.588, -0.784};
  const double speed = 0.1;
  const double kappa = 0.5;
  // Towards the wall (closed form) and away from it (series). At this
  // eccentricity of 0.98, s = 0.04 is below the switch at 0.1.
  for (const auto &[name, sign] :
       {std::pair<std::string, double>{"closed", 1}, {"series", -1}}) {
    const Vector<double> velocity{sign * 0.6, sign * -0.8};
    // The comparison is fair only if both calculate the same.
    const auto kernel =
        TestType::force_derivatives(position, velocity, speed, kappa);
    const auto loops = plain<TestType>(position, velocity, speed, kappa);
    REQUIRE(std::abs(kernel.position[1][1] / loops.position[1][1] - 1) < 1e-9);

    BENCHMARK(name + ": force") {
      return TestType::force(position, velocity, speed, kappa);
    };
    BENCHMARK(name + ": force and derivatives") {
      return TestType::force_derivatives(position, velocity, speed, kappa);
    };
    BENCHMARK(name + ": force and derivatives, plain loops") {
      return plain<TestType>(position, velocity, speed, kappa);
    };
  }
}

TEST_CASE("bench: contact", "[.benchmark]") {
  const Vector<double> position{0.588, -0.784};
  const std::array parameters{30.0, 50.0, 0.15};
  const auto force = AsperityContact::force<double>(position, parameters);
  const auto loops = plain_contact(position, parameters);
  REQUIRE(std::abs(force[1] / loops[1] - 1) < 1e-12);

  BENCHMARK("force") {
    return AsperityContact::force<double>(position, parameters);
  };
  BENCHMARK("force and derivatives") {
    return AsperityContact::force_derivatives(position, parameters);
  };
  BENCHMARK("force, plain loops") {
    return plain_contact(position, parameters);
  };
}
