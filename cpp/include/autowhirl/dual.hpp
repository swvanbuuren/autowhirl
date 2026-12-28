// Dual numbers: a value with its derivatives with respect to N variables
// (forward-mode differentiation). Only the tests use them, to check the
// analytical derivatives of the models: docs/numerics/derivatives.md.
#pragma once

#include <array>
#include <cmath>
#include <compare>
#include <cstddef>

namespace autowhirl {

template <std::size_t N> struct Dual {
  double value{};
  std::array<double, N> derivative{};

  Dual() = default;
  Dual(double constant) : value{constant} {}

  // The variable with this index.
  static Dual variable(double value, std::size_t index) {
    Dual result{value};
    result.derivative[index] = 1.0;
    return result;
  }

  friend Dual operator+(const Dual &a, const Dual &b) {
    return combine(a.value + b.value, 1.0, a, 1.0, b);
  }
  friend Dual operator-(const Dual &a, const Dual &b) {
    return combine(a.value - b.value, 1.0, a, -1.0, b);
  }
  friend Dual operator*(const Dual &a, const Dual &b) {
    return combine(a.value * b.value, b.value, a, a.value, b);
  }
  friend Dual operator/(const Dual &a, const Dual &b) {
    const double ratio = a.value / b.value;
    return combine(ratio, 1.0 / b.value, a, -ratio / b.value, b);
  }
  friend Dual operator-(const Dual &a) { return 0.0 - a; }
  Dual &operator+=(const Dual &other) { return *this = *this + other; }
  Dual &operator-=(const Dual &other) { return *this = *this - other; }

  friend std::partial_ordering operator<=>(const Dual &a, const Dual &b) {
    return a.value <=> b.value;
  }

  friend Dual sqrt(const Dual &a) {
    const double root = std::sqrt(a.value);
    return combine(root, 0.5 / root, a, 0.0, a);
  }
  friend Dual exp(const Dual &a) {
    const double value = std::exp(a.value);
    return combine(value, value, a, 0.0, a);
  }
  friend Dual sin(const Dual &a) {
    return combine(std::sin(a.value), std::cos(a.value), a, 0.0, a);
  }
  friend Dual cos(const Dual &a) {
    return combine(std::cos(a.value), -std::sin(a.value), a, 0.0, a);
  }
  friend Dual atan2(const Dual &y, const Dual &x) {
    const double square = x.value * x.value + y.value * y.value;
    return combine(std::atan2(y.value, x.value), x.value / square, y,
                   -y.value / square, x);
  }

private:
  // A result with the derivatives da * a' + db * b'.
  static Dual combine(double value, double da, const Dual &a, double db,
                      const Dual &b) {
    Dual result{value};
    for (std::size_t i = 0; i < N; ++i)
      result.derivative[i] = da * a.derivative[i] + db * b.derivative[i];
    return result;
  }
};

} // namespace autowhirl
