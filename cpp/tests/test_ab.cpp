// Checks of the "ab" demo model without AUTO. A test framework is added
// with the first real model (phase 2).
#include <array>
#include <cmath>
#include <cstdio>

#include <autowhirl/models/ab.hpp>

namespace {

int failures = 0;

void check(bool ok, const char *what) {
  if (!ok) {
    std::fprintf(stderr, "FAILED: %s\n", what);
    ++failures;
  }
}

} // namespace

int main() {
  using autowhirl::models::AB;

  // The start point is a steady state.
  std::array<double, 2> u{};
  std::array<double, 36> par{};
  AB::start(u, par);
  std::array<double, 2> f{};
  AB::rhs<double>(u, par, f);
  check(f[0] == 0.0 && f[1] == 0.0, "start point is a steady state");

  // A steady state on the branch, parametrised by u1:
  // u2 = B u1 / (1 + beta), D = u1 exp(-u2) / (1 - u1).
  const double u1 = 0.4;
  const double u2 = par[1] * u1 / (1.0 + par[2]);
  par[0] = u1 * std::exp(-u2) / (1.0 - u1);
  u = {u1, u2};
  AB::rhs<double>(u, par, f);
  check(std::abs(f[0]) < 1e-14 && std::abs(f[1]) < 1e-14,
        "parametrised branch point is a steady state");

  return failures == 0 ? 0 : 1;
}
