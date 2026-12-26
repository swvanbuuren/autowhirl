// AUTO-07p demo "ab": a first-order exothermic reaction A -> B in a
// continuously stirred tank reactor. Used to check the toolchain end to end;
// not part of the rotor-bearing analysis.
//
//   u1' = -u1 + D (1 - u1) exp(u2)
//   u2' = -u2 + B D (1 - u1) exp(u2) - beta u2
//
// Parameters: PAR(1) = D (Damkoehler number), PAR(2) = B, PAR(3) = beta.
#pragma once

#include <cmath>
#include <cstddef>
#include <span>

namespace autowhirl::models {

struct AB {
  static constexpr std::size_t ndim = 2;
  static constexpr std::size_t npar = 3;

  template <class T>
  static void rhs(std::span<const T, ndim> u, std::span<const T, npar> par,
                  std::span<T, ndim> f) {
    using std::exp;
    const T d = par[0];
    const T b = par[1];
    const T beta = par[2];
    const T reaction = d * (1 - u[0]) * exp(u[1]);
    f[0] = -u[0] + reaction;
    f[1] = -u[1] + b * reaction - beta * u[1];
  }

  // Trivial steady state at D = 0; B and beta as in the toolchain test.
  static void start(std::span<double, ndim> u, std::span<double, npar> par) {
    u[0] = 0.0;
    u[1] = 0.0;
    par[0] = 0.0;
    par[1] = 14.0;
    par[2] = 1.5;
  }
};

} // namespace autowhirl::models
