// Time integration of a model over many equal intervals, such as revolutions
// of the rotor. Equations and labels: docs/numerics/integration.md.
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <limits>
#include <span>
#include <utility>
#include <vector>

#include <autowhirl/columns.hpp>

namespace autowhirl {

// A model that can be integrated. Its first `rotor_states` states describe the
// motion. The others only generate the unbalance: they return to their start
// values after each interval, and are left out of the Lyapunov exponent.
template <class M>
concept Integrable = requires(std::span<const double, M::ndim> u,
                              std::span<const double, M::npar> par) {
  M::measures(u, par);
} && (M::rotor_states <= M::ndim);

struct IntegrationSettings {
  double interval{};
  std::size_t skipped{};  // intervals at the start that are not recorded
  std::size_t recorded{}; // intervals after them
  double tolerance{};
  // The calculation stops where the first measure reaches this value.
  double limit = std::numeric_limits<double>::infinity();
};

// What is recorded of each interval; fewer than requested if it stopped.
template <class M> struct Interval {
  std::array<double, M::ndim> end{};
  // The largest measures.
  decltype(M::measures(
      std::declval<std::span<const double, M::ndim>>(),
      std::declval<std::span<const double, M::npar>>())) maxima{};
  // eq:conical-share over the interval, if the model defines it.
  double share{};
  // eq:interval-growth
  double growth{};
};

namespace integration {

// eq:dormand-prince: the coefficients of the stages. The last row is also the
// result of the step.
inline constexpr std::array<std::array<double, 6>, 6> stages{{
    {1.0 / 5.0},
    {3.0 / 40.0, 9.0 / 40.0},
    {44.0 / 45.0, -56.0 / 15.0, 32.0 / 9.0},
    {19372.0 / 6561.0, -25360.0 / 2187.0, 64448.0 / 6561.0, -212.0 / 729.0},
    {9017.0 / 3168.0, -355.0 / 33.0, 46732.0 / 5247.0, 49.0 / 176.0,
     -5103.0 / 18656.0},
    {35.0 / 384.0, 0.0, 500.0 / 1113.0, 125.0 / 192.0, -2187.0 / 6784.0,
     11.0 / 84.0},
}};
// The difference to the result of order 4.
inline constexpr std::array error{
    71.0 / 57600.0,      0.0,          -71.0 / 16695.0, 71.0 / 1920.0,
    -17253.0 / 339200.0, 22.0 / 525.0, -1.0 / 40.0};

// More steps than this in one interval mean that the motion has no
// continuation, such as at the wall.
inline constexpr std::size_t most_steps = 100'000;

// Integrates over one interval, which the last step ends exactly. `step` is
// the size of the first step and becomes that of the next one. Stops and
// returns false if `accept` rejects the state after a step, or if there are too
// many steps.
template <std::size_t N>
bool advance(const auto &rhs, std::array<double, N> &u, double &step,
             double interval, double tolerance, const auto &accept) {
  using State = std::array<double, N>;
  std::array<State, 7> k{rhs(u)};
  double time = 0.0;
  for (std::size_t count = 0; count < most_steps; ++count) {
    const bool last = step >= interval - time;
    const double h = last ? interval - time : step;
    State next{};
    for (std::size_t i = 0; i < stages.size(); ++i) {
      for (std::size_t n = 0; n < N; ++n) {
        double sum = 0.0;
        for (std::size_t j = 0; j <= i; ++j)
          sum += stages[i][j] * k[j][n];
        next[n] = u[n] + h * sum;
      }
      k[i + 1] = rhs(next);
    }
    // eq:step-error
    double deviation = 0.0;
    for (std::size_t n = 0; n < N; ++n) {
      double sum = 0.0;
      for (std::size_t j = 0; j < error.size(); ++j)
        sum += error[j] * k[j][n];
      const double scale = 1.0 + std::max(std::abs(u[n]), std::abs(next[n]));
      const double part = h * sum / (tolerance * scale);
      deviation += part * part / static_cast<double>(N);
    }
    // Also true if the deviation is not a number: a stage was beyond the wall.
    if (!(deviation <= 1.0)) {
      const double factor = 0.9 * std::pow(deviation, -0.1);
      step = h * (factor > 0.2 ? factor : 0.2);
      continue;
    }
    // eq:step-size
    const double factor =
        deviation > 0.0 ? std::min(5.0, 0.9 * std::pow(deviation, -0.1)) : 5.0;
    // The last step can be much shorter than the error allows.
    step = last ? std::max(step, h * factor) : h * factor;
    u = next;
    k[0] = k[6];
    if (!accept(u, h))
      return false;
    if (last)
      return true;
    time += h;
  }
  return false;
}

// eq:variation: the model, followed by a small deviation of the rotor.
template <Integrable M>
std::array<double, M::ndim + M::rotor_states>
with_variation(const std::array<double, M::ndim + M::rotor_states> &state,
               std::span<const double, M::npar> par) {
  std::array<double, M::ndim + M::rotor_states> rate{};
  std::array<double, M::ndim * M::ndim> by_state{};
  std::array<double, M::ndim * M::npar> by_parameter{};
  const Columns<M::ndim, M::ndim> dfdu(by_state.data());
  M::derivatives(std::span(state).template first<M::ndim>(), par,
                 std::span(rate).template first<M::ndim>(), dfdu,
                 Columns<M::ndim, M::npar>(by_parameter.data()));
  for (std::size_t j = 0; j < M::rotor_states; ++j)
    for (std::size_t i = 0; i < M::rotor_states; ++i)
      rate[M::ndim + i] += dfdu[i, j] * state[M::ndim + j];
  return rate;
}

} // namespace integration

// Integrates a model from the state `start`.
template <Integrable M>
std::vector<Interval<M>> integrate(const std::array<double, M::ndim> &start,
                                   std::span<const double, M::npar> par,
                                   const IntegrationSettings &settings) {
  constexpr bool shared =
      requires(std::span<const double, M::ndim> u) { M::share(u); };
  std::vector<Interval<M>> result;
  Interval<M> interval{};
  // Of the share: its parts at the end of the last step, and their integrals.
  std::array<double, 2> parts{};
  std::array<double, 2> integrals{};
  const auto accept = [&](const auto &state, double h) {
    const auto u = std::span(state).template first<M::ndim>();
    const auto measures = M::measures(u, par);
    for (std::size_t i = 0; i < measures.size(); ++i)
      interval.maxima[i] = std::max(interval.maxima[i], measures[i]);
    if constexpr (shared) {
      const auto before = std::exchange(parts, M::share(u));
      for (std::size_t i = 0; i < parts.size(); ++i)
        integrals[i] += 0.5 * h * (before[i] + parts[i]);
    }
    return measures[0] < settings.limit;
  };
  const auto restore = [&](auto &state) {
    std::copy(start.begin() + M::rotor_states, start.end(),
              state.begin() + M::rotor_states);
  };
  double step = 1e-3 * settings.interval;

  auto u = start;
  const auto rhs = [&](const std::array<double, M::ndim> &state) {
    std::array<double, M::ndim> rate{};
    M::template rhs<double>(state, par, rate);
    return rate;
  };
  for (std::size_t i = 0; i < settings.skipped; ++i) {
    if (!integration::advance(rhs, u, step, settings.interval,
                              settings.tolerance, accept))
      return result;
    restore(u);
  }

  std::array<double, M::ndim + M::rotor_states> state{};
  std::ranges::copy(u, state.begin());
  const std::span variation = std::span(state).template last<M::rotor_states>();
  // Any direction, but not one that a symmetry of the model preserves.
  for (std::size_t i = 0; i < M::rotor_states; ++i)
    variation[i] = 1.0 / static_cast<double>(i + 1);
  const auto extended = [&](const auto &values) {
    return integration::with_variation<M>(values, par);
  };
  const auto length = [&] {
    double sum = 0.0;
    for (const double value : variation)
      sum += value * value;
    return std::sqrt(sum);
  };
  if constexpr (shared)
    parts = M::share(u);
  for (std::size_t i = 0; i < settings.recorded; ++i) {
    const double before = length();
    for (double &value : variation)
      value /= before;
    interval = {};
    integrals = {};
    if (!integration::advance(extended, state, step, settings.interval,
                              settings.tolerance, accept))
      return result;
    restore(state);
    std::ranges::copy(std::span(state).template first<M::ndim>(),
                      interval.end.begin());
    interval.share = integrals[1] > 0.0 ? integrals[0] / integrals[1] : 0.0;
    interval.growth = std::log(length());
    result.push_back(interval);
  }
  return result;
}

} // namespace autowhirl
