// Symmetric rigid rotor on two identical bearings. Equations and labels:
// docs/theory/rotors/symmetric.md.
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <ranges>
#include <span>

#include <autowhirl/bearings/film.hpp>
#include <autowhirl/columns.hpp>
#include <autowhirl/rotors/parts.hpp>

namespace autowhirl::rotors {

// eq:symmetric-rotor-auto. Without unbalance (Unbalanced = false) the
// oscillator, states 5 and 6, is left out, so that AUTO reports the stability
// of the rotor; the parameter for the unbalance then has no effect.
//
// States: eps_x, eps_x', eps_y, eps_y', sin, cos.
// Parameters: speed, load, unbalance, kappa, and those of the contact.
template <class Bearing, class Contact, bool Unbalanced> struct SymmetricRotor {
  using Force = Journal<Bearing, Contact>;
  static constexpr std::size_t rotor_states = 4;
  static constexpr std::size_t ndim = rotor_states + (Unbalanced ? 2 : 0);
  static constexpr std::size_t npar = shared_parameters<Contact>;

  template <class T>
  static void rhs(std::span<const T, ndim> u, std::span<const T, npar> par,
                  std::span<T, ndim> f) {
    motion(u, par, Force::template force<T>(u.template first<4>(), par), f);
  }

  // eq:symmetric-rotor-dfdu and eq:symmetric-rotor-dfdp
  static void derivatives(std::span<const double, ndim> u,
                          std::span<const double, npar> par,
                          std::span<double, ndim> f, Columns<ndim, ndim> dfdu,
                          Columns<ndim, npar> dfdp) {
    const double speed = par[0];
    const double load = par[1];
    const double unbalance = par[2];
    const auto [force, by_state, by_parameter] =
        Force::derivatives(u.template first<4>(), par);
    const double scale = 2.0 / load;
    motion(u, par, force, f);
    template for (constexpr std::size_t i : {0uz, 1uz}) {
      constexpr std::size_t row = 2 * i + 1;
      dfdu[row - 1, row] = 1.0;
      template for (constexpr std::size_t j : {0uz, 1uz, 2uz, 3uz})
          dfdu[row, j] = scale *by_state[i][j];
      template for (constexpr std::size_t j : std::views::iota(0uz, npar))
          dfdp[row, j] = scale *by_parameter[i][j];
      dfdp[row, 1] = -scale / load * force[i];
    }
    if constexpr (Unbalanced) {
      const double sine = u[4];
      const double cosine = u[5];
      const double amplitude = speed * speed * unbalance;
      dfdu[1, 5] = amplitude;
      dfdu[3, 4] = amplitude;
      dfdp[1, 0] += 2.0 * speed * unbalance * cosine;
      dfdp[3, 0] += 2.0 * speed * unbalance * sine;
      dfdp[1, 2] = speed * speed * cosine;
      dfdp[3, 2] = speed * speed * sine;
      oscillate_derivatives(u, speed, dfdu, dfdp);
    }
  }

  // The eccentricity ratio.
  static std::array<double, 1> measures(std::span<const double, ndim> u,
                                        std::span<const double, npar>) {
    return {std::sqrt(u[0] * u[0] + u[2] * u[2])};
  }

  // Valid parameters with a centered journal. This is no equilibrium: a run
  // sets its own start in the constants.
  static void start(std::span<double, ndim> u, std::span<double, npar> par) {
    std::ranges::fill(u, 0.0);
    start_parameters<Contact>(par);
  }

private:
  template <class T>
  static void motion(std::span<const T, ndim> u, std::span<const T, npar> par,
                     const bearings::Vector<T> &force, std::span<T, ndim> f) {
    const T &speed = par[0];
    const T scale = 2.0 / par[1];
    f[0] = u[1];
    f[1] = scale * force[0];
    f[2] = u[3];
    f[3] = scale * force[1] - 1.0;
    if constexpr (Unbalanced) {
      const T amplitude = speed * speed * par[2];
      f[1] += amplitude * u[5];
      f[3] += amplitude * u[4];
      oscillate(u, speed, f);
    }
  }
};

} // namespace autowhirl::rotors
