// The linear system of the film of a tilted journal, in complex harmonics.
// Equations and labels: docs/theory/bearings/galerkin-tilted.md.
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>

#include <autowhirl/lanes.hpp>

namespace autowhirl::bearings::detail {

// The coefficients of exp(i n vartheta) for all axial functions. A real
// function has conjugate coefficients for n and -n, so only n >= 0 is kept.
template <class T, std::size_t M> struct Harmonic {
  std::array<T, M> re{}, im{};
};

// M x M elements of the matrix, by columns.
template <class T, std::size_t M> using Block = std::array<Harmonic<T, M>, M>;

// The Cholesky factor of eq:tilted-complex. The unknowns are the harmonics -N
// to N, eliminated from both ends. Because the elements for (-l, -n) are the
// conjugates of those for (l, n), the elimination from -N repeats that from N,
// and only the latter is calculated. Both meet at the harmonics -2 to 2.
template <class T, std::size_t N, std::size_t M> class TiltedFactor {
public:
  static constexpr int reach = 5; // harmonics on each side that are coupled

  // The matrices P (slopes) and Q (values) of eq:tilted-complex, by the
  // distance d = n - l.
  using Blocks = std::array<Block<T, M>, reach + 1>;

  TiltedFactor(const Blocks &slopes, const Blocks &values) {
    for (int n = last; n >= -middle; --n)
      for (int l = n; l >= std::max(n - reach, -middle); --l)
        eliminate(slopes, values, l, n);
  }

  // Solves the system for Count right-hand sides with the harmonics 0 to Last.
  template <int Last, std::size_t Count>
  void
  solve(std::array<std::array<Harmonic<T, M>, N + 1>, Count> &unknowns) const {
    std::array<Values<Count>, columns> x{};
    for (int n = -Last; n <= Last; ++n)
      if (n >= -middle)
        for (std::size_t m = 0; m < M; ++m)
          for (std::size_t i = 0; i < Count; ++i) {
            const auto &from =
                unknowns[i][static_cast<std::size_t>(std::abs(n))];
            x[column(n)][m].re[i] = from.re[m];
            x[column(n)][m].im[i] = n < 0 ? -from.im[m] : from.im[m];
          }
    for (int n = Last; n >= -middle; --n)
      forward(x, n);
    for (int n = -middle; n <= last; ++n)
      backward(x, n);
    for (std::size_t n = 0; n <= N; ++n)
      for (std::size_t m = 0; m < M; ++m)
        for (std::size_t i = 0; i < Count; ++i) {
          unknowns[i][n].re[m] = x[n + middle][m].re[i];
          unknowns[i][n].im[m] = x[n + middle][m].im[i];
        }
  }

private:
  using L = Lanes<T, M>;

  static constexpr int last = static_cast<int>(N);
  static constexpr int middle = 2;
  static constexpr std::size_t columns = N + 1 + middle;
  static_assert(last > middle && M % 2 == 0);

  static constexpr std::size_t column(int n) {
    return static_cast<std::size_t>(n + middle);
  }

  // The factor for the harmonics (l, n), with l <= n.
  const Block<T, M> &factor(int l, int n) const {
    return factors[column(n)][static_cast<std::size_t>(n - l)];
  }

  // Two columns at a time: one alone would wait for its own additions.
  struct Pair {
    std::array<L, 2> re{}, im{};
  };

  // Subtracts the first `count` columns of a b^H, or its conjugate, from the
  // elements in the columns col and col + 1.
  template <bool Conjugate>
  static void subtract(Pair &sum, const Block<T, M> &a, const Block<T, M> &b,
                       std::size_t col, std::size_t count) {
    auto [re, im] = sum;
    for (std::size_t k = 0; k < count; ++k) {
      const L a_re{a[k].re};
      const L a_im{a[k].im};
      template for (constexpr std::size_t i : {0uz, 1uz}) {
        const L b_re = b[k].re[col + i];
        const L b_im = b[k].im[col + i];
        re[i] -= a_re * b_re;
        re[i] -= a_im * b_im;
        if constexpr (Conjugate) {
          im[i] += a_im * b_re;
          im[i] -= a_re * b_im;
        } else {
          im[i] -= a_im * b_re;
          im[i] += a_re * b_im;
        }
      }
    }
    sum = {re, im};
  }

  void eliminate(const Blocks &slopes, const Blocks &values, int l, int n) {
    const auto distance = static_cast<std::size_t>(n - l);
    const Block<T, M> &slope = slopes[distance];
    const Block<T, M> &value = values[distance];
    const L product = static_cast<double>(l * n);
    Block<T, M> &result = factors[column(n)][distance];
    const Block<T, M> &pivots = factor(n, n);
    std::array<T, M> &scale = inverse[column(n)];
    for (std::size_t col = 0; col < M; col += 2) {
      Pair sum{};
      template for (constexpr std::size_t i : {0uz, 1uz}) {
        sum.re[i] = product * L{slope[col + i].re} + L{value[col + i].re};
        sum.im[i] = product * L{slope[col + i].im} + L{value[col + i].im};
      }
      for (int p = n + 1; p <= std::min(l + reach, last); ++p)
        subtract<false>(sum, factor(l, p), factor(n, p), col, M);
      if (n <= middle)
        for (int p = middle + 1; p <= std::min(reach - n, last); ++p)
          subtract<true>(sum, factor(-l, p), factor(-n, p), col, M);
      subtract<false>(sum, result, pivots, col, col);

      const auto finish = [&](std::size_t i) {
        if (l == n) {
          using std::sqrt;
          std::array<T, M> diagonal{};
          store(sum.re[i], diagonal);
          scale[col + i] = 1.0 / sqrt(diagonal[col + i]);
        }
        const L factor_of = scale[col + i];
        sum.re[i] = sum.re[i] * factor_of;
        sum.im[i] = sum.im[i] * factor_of;
        store(sum.re[i], result[col + i].re);
        store(sum.im[i], result[col + i].im);
      };
      finish(0);
      const L b_re = pivots[col].re[col + 1];
      const L b_im = pivots[col].im[col + 1];
      sum.re[1] -= sum.re[0] * b_re + sum.im[0] * b_im;
      sum.im[1] -= sum.im[0] * b_re - sum.re[0] * b_im;
      finish(1);
    }
  }

  // The values of one harmonic, for all right-hand sides side by side.
  template <std::size_t Count> using Values = std::array<Harmonic<T, Count>, M>;

  template <std::size_t Count> struct Sums {
    std::array<Lanes<T, Count>, M> re{}, im{};

    explicit Sums(const Values<Count> &values) {
      for (std::size_t m = 0; m < M; ++m) {
        re[m] = Lanes<T, Count>{values[m].re};
        im[m] = Lanes<T, Count>{values[m].im};
      }
    }
    // Subtracts (a_re + i a_im) b, or its conjugate.
    template <bool Conjugate = false>
    void subtract(std::size_t m, const T &a_re, const T &a_im,
                  const Harmonic<T, Count> &b) {
      const Lanes<T, Count> b_re{b.re};
      const Lanes<T, Count> b_im{b.im};
      const Lanes<T, Count> factor_re = a_re;
      const Lanes<T, Count> factor_im = a_im;
      re[m] -= factor_re * b_re;
      re[m] += factor_im * b_im;
      if constexpr (Conjugate) {
        im[m] += factor_re * b_im;
        im[m] += factor_im * b_re;
      } else {
        im[m] -= factor_re * b_im;
        im[m] -= factor_im * b_re;
      }
    }
    void finish(std::size_t m, const T &scale, Harmonic<T, Count> &result) {
      const Lanes<T, Count> factor = scale;
      store(factor * re[m], result.re);
      store(factor * im[m], result.im);
    }
  };

  template <std::size_t Count>
  void forward(std::array<Values<Count>, columns> &x, int n) const {
    Sums<Count> sums{x[column(n)]};
    for (int p = n + 1; p <= std::min(n + reach, last); ++p)
      for (std::size_t k = 0; k < M; ++k) {
        const Harmonic<T, M> &a = factor(n, p)[k];
        for (std::size_t m = 0; m < M; ++m)
          sums.subtract(m, a.re[m], a.im[m], x[column(p)][k]);
      }
    // The harmonics below -2: the conjugate of the product for the others.
    if (n <= middle)
      for (int p = middle + 1; p <= std::min(reach - n, last); ++p)
        for (std::size_t k = 0; k < M; ++k) {
          const Harmonic<T, M> &a = factor(-n, p)[k];
          for (std::size_t m = 0; m < M; ++m)
            sums.template subtract<true>(m, a.re[m], a.im[m], x[column(p)][k]);
        }
    for (std::size_t k = 0; k < M; ++k) {
      sums.finish(k, inverse[column(n)][k], x[column(n)][k]);
      const Harmonic<T, M> &a = factor(n, n)[k];
      for (std::size_t m = k + 1; m < M; ++m)
        sums.subtract(m, a.re[m], a.im[m], x[column(n)][k]);
    }
  }

  template <std::size_t Count>
  void backward(std::array<Values<Count>, columns> &x, int n) const {
    Sums<Count> sums{x[column(n)]};
    for (int l = std::max(n - reach, -middle); l < n; ++l) {
      const Block<T, M> &a = factor(l, n);
      for (std::size_t k = 0; k < M; ++k)
        for (std::size_t m = 0; m < M; ++m)
          sums.subtract(m, a[m].re[k], -a[m].im[k], x[column(l)][k]);
    }
    for (std::size_t k = M; k-- > 0;) {
      sums.finish(k, inverse[column(n)][k], x[column(n)][k]);
      const Block<T, M> &a = factor(n, n);
      for (std::size_t m = 0; m < k; ++m)
        sums.subtract(m, a[m].re[k], -a[m].im[k], x[column(n)][k]);
    }
  }

  std::array<Blocks, columns> factors{};
  std::array<std::array<T, M>, columns> inverse{}; // of the diagonal
};

} // namespace autowhirl::bearings::detail
