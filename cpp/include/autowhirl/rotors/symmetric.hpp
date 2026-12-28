// Symmetric rigid rotor on two identical bearings. Equations and labels:
// docs/theory/rotors/symmetric.md.
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <span>

#include <autowhirl/bearings/film.hpp>
#include <autowhirl/columns.hpp>
#include <autowhirl/contact/asperity.hpp>

namespace autowhirl::rotors {

// eq:symmetric-rotor-auto. Without unbalance (Unbalanced = false) the
// oscillator, states 5 and 6, is left out, so that AUTO reports the stability
// of the rotor; the parameter for the unbalance then has no effect.
//
// States: eps_x, eps_x', eps_y, eps_y', sin, cos.
// Parameters: speed, load, unbalance, kappa, and those of the contact.
template <class Bearing, class Contact, bool Unbalanced> struct SymmetricRotor {
  static constexpr std::size_t ndim = Unbalanced ? 6 : 4;
  static constexpr std::size_t npar = 4 + Contact::npar;

  template <class T>
  static void rhs(std::span<const T, ndim> u, std::span<const T, npar> par,
                  std::span<T, ndim> f) {
    auto force =
        Bearing::template force<T>({u[0], u[2]}, {u[1], u[3]}, par[0], par[3]);
    if constexpr (has_contact) {
      const auto [x, y] = Contact::template force<T>(
          {u[0], u[2]}, par.template last<Contact::npar>());
      force[0] += x;
      force[1] += y;
    }
    motion(u, par, force, f);
  }

  // eq:symmetric-rotor-dfdu and eq:symmetric-rotor-dfdp
  static void derivatives(std::span<const double, ndim> u,
                          std::span<const double, npar> par,
                          std::span<double, ndim> f, Columns<ndim, ndim> dfdu,
                          Columns<ndim, npar> dfdp) {
    const double speed = par[0];
    const double load = par[1];
    const double unbalance = par[2];
    auto [force, by_position, by_velocity, by_speed, by_kappa] =
        Bearing::template force_derivatives<double>({u[0], u[2]}, {u[1], u[3]},
                                                    speed, par[3]);
    const double scale = 2.0 / load;
    if constexpr (has_contact) {
      const auto contact = Contact::force_derivatives(
          {u[0], u[2]}, par.template last<Contact::npar>());
      template for (constexpr std::size_t i : {0uz, 1uz}) {
        constexpr std::size_t row = 2 * i + 1;
        force[i] += contact.force[i];
        by_position[i][0] += contact.position[i][0];
        by_position[i][1] += contact.position[i][1];
        dfdp[row, 4] = scale * contact.parameters[i][0];
        dfdp[row, 5] = scale * contact.parameters[i][1];
        dfdp[row, 6] = scale * contact.friction[i];
      }
    }
    motion(u, par, force, f);
    template for (constexpr std::size_t i : {0uz, 1uz}) {
      constexpr std::size_t row = 2 * i + 1;
      dfdu[row - 1, row] = 1.0;
      dfdu[row, 0] = scale * by_position[i][0];
      dfdu[row, 1] = scale * by_velocity[i][0];
      dfdu[row, 2] = scale * by_position[i][1];
      dfdu[row, 3] = scale * by_velocity[i][1];
      dfdp[row, 0] = scale * by_speed[i];
      dfdp[row, 1] = -scale / load * force[i];
      dfdp[row, 3] = scale * by_kappa[i];
    }
    if constexpr (Unbalanced) {
      const double sine = u[4];
      const double cosine = u[5];
      const double amplitude = speed * speed * unbalance;
      dfdu[1, 5] = amplitude;
      dfdu[3, 4] = amplitude;
      dfdu[4, 4] = 1.0 - 3.0 * sine * sine - cosine * cosine;
      dfdu[4, 5] = speed - 2.0 * sine * cosine;
      dfdu[5, 4] = -speed - 2.0 * sine * cosine;
      dfdu[5, 5] = 1.0 - sine * sine - 3.0 * cosine * cosine;
      dfdp[1, 0] += 2.0 * speed * unbalance * cosine;
      dfdp[3, 0] += 2.0 * speed * unbalance * sine;
      dfdp[1, 2] = speed * speed * cosine;
      dfdp[3, 2] = speed * speed * sine;
      dfdp[4, 0] = cosine;
      dfdp[5, 0] = -sine;
    }
  }

  // The eccentricity ratio.
  static double measure(std::span<const double, ndim> u) {
    return std::sqrt(u[0] * u[0] + u[2] * u[2]);
  }

  // Valid parameters with a centered journal. This is no equilibrium: a run
  // sets its own start in the constants.
  static void start(std::span<double, ndim> u, std::span<double, npar> par) {
    std::ranges::fill(u, 0.0);
    par[0] = 1.0;
    par[1] = 1.0;
    par[2] = 0.0;
    par[3] = 0.5;
    if constexpr (has_contact)
      std::ranges::copy(std::array{30.0, 50.0, 0.0}, par.begin() + 4);
  }

private:
  static constexpr bool has_contact = Contact::npar > 0;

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
      const T growth = 1.0 - (u[4] * u[4] + u[5] * u[5]);
      f[1] += amplitude * u[5];
      f[3] += amplitude * u[4];
      f[4] = u[4] * growth + speed * u[5];
      f[5] = u[5] * growth - speed * u[4];
    }
  }
};

} // namespace autowhirl::rotors
