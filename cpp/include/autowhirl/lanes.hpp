// The same calculation for several values at once, written like one for a
// single value: vector instructions for double, and a plain array for the dual
// numbers of the tests.
#pragma once

#include <array>
#include <cstddef>
#include <ranges>
#include <simd>
#include <type_traits>

namespace autowhirl {

// The operations of std::simd::vec that the kernels use.
template <class T, std::size_t Size> struct LaneArray {
  std::array<T, Size> value{};

  LaneArray() = default;
  // The same value in all lanes.
  LaneArray(const T &scalar) { value.fill(scalar); }
  LaneArray(double constant) : LaneArray{T{constant}} {}
  explicit LaneArray(const std::array<double, Size> &constants) {
    template for (constexpr std::size_t i : lanes) value[i] = constants[i];
  }
  explicit LaneArray(const std::array<T, Size> &values) : value{values} {}

  const T &operator[](std::size_t lane) const { return value[lane]; }

  friend LaneArray operator+(LaneArray a, const LaneArray &b) {
    template for (constexpr std::size_t i : lanes) a.value[i] += b.value[i];
    return a;
  }
  friend LaneArray operator-(LaneArray a, const LaneArray &b) {
    template for (constexpr std::size_t i : lanes) a.value[i] -= b.value[i];
    return a;
  }
  friend LaneArray operator*(LaneArray a, const LaneArray &b) {
    template for (constexpr std::size_t i : lanes) a.value[i] =
        a.value[i] * b.value[i];
    return a;
  }
  friend LaneArray operator/(LaneArray a, const LaneArray &b) {
    template for (constexpr std::size_t i : lanes) a.value[i] =
        a.value[i] / b.value[i];
    return a;
  }
  friend LaneArray operator-(const LaneArray &a) { return 0.0 - a; }
  LaneArray &operator+=(const LaneArray &other) {
    return *this = *this + other;
  }
  LaneArray &operator-=(const LaneArray &other) {
    return *this = *this - other;
  }

  friend T reduce(const LaneArray &a) {
    T sum = 0.0;
    template for (constexpr std::size_t i : lanes) sum += a.value[i];
    return sum;
  }

private:
  static constexpr auto lanes = std::views::iota(0uz, Size);
};

template <class T, std::size_t Size>
using Lanes =
    std::conditional_t<std::is_same_v<T, double>, std::simd::vec<double, Size>,
                       LaneArray<T, Size>>;

template <class T, std::size_t Size>
void store(const LaneArray<T, Size> &from, std::array<T, Size> &to) {
  to = from.value;
}
template <std::size_t Size>
void store(const std::simd::vec<double, Size> &from,
           std::array<double, Size> &to) {
  std::simd::unchecked_store(from, to);
}

} // namespace autowhirl
