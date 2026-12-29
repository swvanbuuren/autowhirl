// Force of touching asperities (Greenwood and Williamson) with Coulomb
// friction, and its derivatives. Equations and labels:
// docs/theory/bearings/contact.md.
#pragma once

#include <array>
#include <cmath>
#include <cstddef>
#include <numbers>
#include <span>

#include <autowhirl/bearings/film.hpp>

namespace autowhirl::contact {

namespace detail {

// The film thickness at a node is 1 - eps * cosine.
struct Node {
  double cosine{}, weight{};
};

} // namespace detail

// For a rotor without contact.
struct NoContact {
  static constexpr std::size_t npar = 0;
};

// One rough surface (n = 3/2). Parameters: c_GW, Lambda, mu_c.
struct AsperityContact {
  static constexpr std::size_t npar = 3;

  template <class T> using Parameters = std::span<const T, npar>;

  struct ForceDerivatives {
    bearings::Vector<double> force;
    bearings::Matrix<double> position;
    bearings::Matrix<double> parameters; // for c_GW and Lambda
    bearings::Vector<double> friction;   // for mu_c
  };

  // eq:contact-force and eq:contact-friction
  template <class T>
  static bearings::Vector<T> force(const bearings::Vector<T> &position,
                                   Parameters<T> par) {
    using std::sqrt;
    const auto &[x, y] = position;
    const T factor =
        -3.0 * par[0] * integral<false>(sqrt(x * x + y * y), par[1]).k;
    return {factor * (x - par[2] * y), factor * (y + par[2] * x)};
  }

  // The same with eq:contact-derivatives.
  static ForceDerivatives
  force_derivatives(const bearings::Vector<double> &position,
                    Parameters<double> par) {
    const auto &[x, y] = position;
    const double stiffness = -3.0 * par[0];
    const double friction = par[2];
    const double eccentricity = std::sqrt(x * x + y * y);
    const auto [k, k_eccentricity, k_clearance] =
        integral<true>(eccentricity, par[1]);
    // The second term vanishes for a centered journal.
    const double slope =
        eccentricity > 0.0 ? k_eccentricity / eccentricity : 0.0;
    // Position and force without friction, turned by 1 + mu_c S.
    const double px = x - friction * y;
    const double py = y + friction * x;
    return {.force = {stiffness * k * px, stiffness * k * py},
            .position = {{{stiffness * (k + slope * px * x),
                           stiffness * (slope * px * y - friction * k)},
                          {stiffness * (slope * py * x + friction * k),
                           stiffness * (k + slope * py * y)}}},
            .parameters = {{{-3.0 * k * px, stiffness * k_clearance * px},
                            {-3.0 * k * py, stiffness * k_clearance * py}}},
            .friction = {-stiffness * k * y, stiffness * k * x}};
  }

private:
  // eq:contact-fit for n = 3/2
  static constexpr double c0 = 3.851;
  static constexpr double slope = 0.478;
  static constexpr double shift = 1.123;

  // Half of the nodes of eq:contact-quadrature, without the two where
  // sin(theta) = 0.
  using Node = detail::Node;
  static constexpr int intervals = 64;
  static constexpr auto nodes = [] {
    std::array<Node, intervals / 2 - 1> result{};
    for (int j = 1; Node &node : result) {
      const double phi = 2.0 * std::numbers::pi * j++ / intervals;
      const double angle = phi - 0.7 * std::sin(phi);
      const double sine = std::sin(angle);
      node = {.cosine = std::cos(angle),
              .weight = 4.0 * std::numbers::pi / intervals *
                        (1.0 - 0.7 * std::cos(phi)) * sine * sine};
    }
    return result;
  }();

  // K and its derivatives (eq:contact-integral-derivatives).
  template <class T> struct Integral {
    T k{}, by_eccentricity{}, by_clearance{};
  };

  template <bool Derivatives, class T>
  static Integral<T> integral(const T &eccentricity, const T &clearance) {
    using std::exp;
    constexpr double factor = 2.0 * c0 * slope * std::numbers::inv_sqrtpi;
    const T steepness = slope * clearance;
    T sum = 0.0;
    T sum_cosine = 0.0;
    T sum_film = 0.0;
    template for (constexpr Node node : nodes) {
      const T film = 1.0 - eccentricity * node.cosine;
      const T x = steepness * film + shift;
      const T value = node.weight * exp(-(x * x));
      sum += value;
      if constexpr (Derivatives) {
        sum_cosine += x * value * node.cosine;
        sum_film += x * value * film;
      }
    }
    const T twice = 2.0 * steepness;
    return {.k = factor * clearance * sum,
            .by_eccentricity = factor * clearance * twice * sum_cosine,
            .by_clearance = factor * (sum - twice * sum_film)};
  }
};

} // namespace autowhirl::contact
