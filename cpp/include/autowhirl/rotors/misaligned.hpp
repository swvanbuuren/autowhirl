// Rigid rotor that tilts, on two identical bearings. Equations and labels:
// docs/theory/rotors/misaligned.md.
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

// The forces on both journals, if each is parallel to its bearing.
template <class Bearing, class Contact> struct ParallelJournals {
  using Force = Journal<Bearing, Contact>;
  using ContactModel = Contact;
  static constexpr std::size_t npar = 10;
  static constexpr std::size_t shared = Force::npar;
  static constexpr std::size_t states = 4; // that a force depends on

  template <class T>
  static std::array<bearings::Vector<T>, 2>
  forces(std::span<const T, 8> u, std::span<const T, npar> par) {
    const auto first = par.template first<shared>();
    return {Force::template force<T>(u.template first<4>(), first),
            Force::template force<T>(u.template last<4>(), first)};
  }

  static std::array<typename Force::Derivatives, 2>
  derivatives(std::span<const double, 8> u, std::span<const double, npar> par) {
    const auto first = par.template first<shared>();
    return {Force::derivatives(u.template first<4>(), first),
            Force::derivatives(u.template last<4>(), first)};
  }

  // The eccentricity ratio of each journal.
  static std::array<double, 2> eccentricities(std::span<const double, 8> u,
                                              std::span<const double, npar>) {
    return {std::sqrt(u[0] * u[0] + u[2] * u[2]),
            std::sqrt(u[4] * u[4] + u[6] * u[6])};
  }

  static void start(std::span<double, npar>) {}
};

// eq:misaligned-rotor-auto. Without unbalance (Unbalanced = false) the
// oscillator, states 9 and 10, is left out, as for the symmetric rotor.
//
// States: eps_x, eps_x', eps_y, eps_y' of journal 1 and 2, sin, cos.
// Parameters: speed, load, unbalance, kappa, those of the contact (always
// present, so that the others keep their number), the angle between the two
// parts of the unbalance, g and gamma. Those after them belong to `Journals`.
template <class Journals, bool Unbalanced> struct MisalignedRotor {
  static constexpr std::size_t rotor_states = 8;
  static constexpr std::size_t ndim = rotor_states + (Unbalanced ? 2 : 0);
  static constexpr std::size_t npar = Journals::npar;

  template <class T>
  static void rhs(std::span<const T, ndim> u, std::span<const T, npar> par,
                  std::span<T, ndim> f) {
    motion<T>(
        u, par,
        Journals::template forces<T>(u.template first<rotor_states>(), par), f);
  }

  // eq:misaligned-rotor-dfdu and eq:misaligned-rotor-dfdp
  static void derivatives(std::span<const double, ndim> u,
                          std::span<const double, npar> par,
                          std::span<double, ndim> f, Columns<ndim, ndim> dfdu,
                          Columns<ndim, npar> dfdp) {
    const double speed = par[0];
    const double load = par[1];
    const double g = par[8];
    const double gamma = par[9];
    const auto forces =
        Journals::derivatives(u.template first<rotor_states>(), par);
    motion<double>(u, par, {forces[0].force, forces[1].force}, f);

    // S delta'
    const bearings::Vector<double> turned{(u[7] - u[3]) / 2.0,
                                          (u[1] - u[5]) / 2.0};
    template for (constexpr std::size_t journal : {0uz, 1uz}) {
      constexpr double side = journal == 0 ? 1.0 : -1.0;
      template for (constexpr std::size_t i : {0uz, 1uz}) {
        constexpr std::size_t row = 4 * journal + 2 * i + 1;
        dfdu[row - 1, row] = 1.0;
        template for (constexpr std::size_t other : {0uz, 1uz}) {
          constexpr double sign = other == 0 ? 1.0 : -1.0;
          const double scale = (1.0 + side * sign * g) / load;
          const auto &force = forces[other].force;
          // The states of the other journal alone, or all of them.
          constexpr std::size_t begin =
              Journals::states == rotor_states ? 0 : 4 * other;
          template for (constexpr std::size_t j :
                        std::views::iota(0uz, Journals::states))
              dfdu[row, begin + j] += scale *forces[other].state[i][j];
          // S has -1 in the first row and 1 in the second.
          dfdu[row, 4 * other + 3 - 2 * i] +=
              side * sign * (i == 0 ? -0.5 : 0.5) * gamma * speed;
          template for (constexpr std::size_t j :
                        std::views::iota(0uz, Journals::shared)) dfdp[row, j] +=
              scale *forces[other].parameter[i][j];
          if constexpr (npar > 10)
            dfdp[row, npar - 1] += scale * forces[other].span[i];
          dfdp[row, 1] -= scale / load * force[i];
          dfdp[row, 8] += side * sign * force[i] / load;
        }
        dfdp[row, 0] += side * gamma * turned[i];
        dfdp[row, 9] = side * speed * turned[i];
      }
    }
    if constexpr (Unbalanced) {
      unbalance_derivatives(u, par, dfdu, dfdp);
      oscillate_derivatives(u, speed, dfdu, dfdp);
    }
  }

  // The eccentricity ratio: the larger one, and that of each journal.
  static std::array<double, 3> measures(std::span<const double, ndim> u,
                                        std::span<const double, npar> par) {
    const auto [first, second] =
        Journals::eccentricities(u.template first<rotor_states>(), par);
    return {std::max(first, second), first, second};
  }

  // Numerator and denominator of eq:conical-share.
  static std::array<double, 2> share(std::span<const double, ndim> u) {
    const double x = u[1] - u[5];
    const double y = u[3] - u[7];
    return {x * x + y * y,
            2.0 * (u[1] * u[1] + u[3] * u[3] + u[5] * u[5] + u[7] * u[7])};
  }

  // Valid parameters with centered journals. This is no equilibrium: a run
  // sets its own start in the constants. Parameters 11 to 16 belong to AUTO,
  // which has already set the period of an orbit there.
  static void start(std::span<double, ndim> u, std::span<double, npar> par) {
    std::ranges::fill(u, 0.0);
    std::ranges::fill(par.template first<10>(), 0.0);
    start_parameters<typename Journals::ContactModel>(
        par.template first<Journals::shared>());
    par[8] = 1.0;
    Journals::start(par);
  }

private:
  // eq:misaligned-rotor-unbalance for the unbalance and speed 1.
  template <class T> struct Directions {
    bearings::Vector<T> first{}, second{};
  };
  template <class T>
  static Directions<T> directions(std::span<const T, ndim> u, const T &angle) {
    using std::cos;
    using std::sin;
    const T c = cos(angle);
    const T s = sin(angle);
    const T &sine = u[ndim - 2];
    const T &cosine = u[ndim - 1];
    return {.first = {0.5 * cosine, 0.5 * sine},
            .second = {0.5 * (cosine * c - sine * s),
                       0.5 * (sine * c + cosine * s)}};
  }

  template <class T>
  static void motion(std::span<const T, ndim> u, std::span<const T, npar> par,
                     const std::array<bearings::Vector<T>, 2> &forces,
                     std::span<T, ndim> f) {
    const T &speed = par[0];
    // What acts on each journal, relative to the load.
    auto [first, second] = forces;
    template for (constexpr std::size_t i : {0uz, 1uz}) {
      first[i] = first[i] / par[1];
      second[i] = second[i] / par[1];
    }
    if constexpr (Unbalanced) {
      const T amplitude = speed * speed * par[2];
      const auto [u1, u2] = directions(u, par[7]);
      template for (constexpr std::size_t i : {0uz, 1uz}) {
        first[i] += amplitude * u1[i];
        second[i] += amplitude * u2[i];
      }
      oscillate(u, speed, f);
    }
    // eq:misaligned-rotor-cylindrical and eq:misaligned-rotor-conical
    const T gyroscopic = 0.5 * par[9] * speed;
    const T tilt_x =
        par[8] * (first[0] - second[0]) - gyroscopic * (u[3] - u[7]);
    const T tilt_y =
        par[8] * (first[1] - second[1]) + gyroscopic * (u[1] - u[5]);
    const T center_x = first[0] + second[0];
    const T center_y = first[1] + second[1] - 1.0;
    f[0] = u[1];
    f[1] = center_x + tilt_x;
    f[2] = u[3];
    f[3] = center_y + tilt_y;
    f[4] = u[5];
    f[5] = center_x - tilt_x;
    f[6] = u[7];
    f[7] = center_y - tilt_y;
  }

  static void unbalance_derivatives(std::span<const double, ndim> u,
                                    std::span<const double, npar> par,
                                    Columns<ndim, ndim> dfdu,
                                    Columns<ndim, npar> dfdp) {
    const double speed = par[0];
    const double unbalance = par[2];
    const double c = std::cos(par[7]);
    const double s = std::sin(par[7]);
    const double amplitude = speed * speed * unbalance;
    const auto [u1, u2] = directions(u, par[7]);
    const bearings::Vector<double> turned{-u2[1], u2[0]};
    template for (constexpr std::size_t journal : {0uz, 1uz}) {
      constexpr double side = journal == 0 ? 1.0 : -1.0;
      const double by_first = 1.0 + side * par[8];
      const double by_second = 1.0 - side * par[8];
      constexpr std::size_t x = 4 * journal + 1;
      constexpr std::size_t y = x + 2;
      const double half = 0.5 * amplitude;
      dfdu[x, ndim - 2] = -half * by_second * s;
      dfdu[x, ndim - 1] = half * (by_first + by_second * c);
      dfdu[y, ndim - 2] = half * (by_first + by_second * c);
      dfdu[y, ndim - 1] = half * by_second * s;
      template for (constexpr std::size_t i : {0uz, 1uz}) {
        constexpr std::size_t row = x + 2 * i;
        const double sum = by_first * u1[i] + by_second * u2[i];
        dfdp[row, 0] += 2.0 * speed * unbalance * sum;
        dfdp[row, 2] = speed * speed * sum;
        dfdp[row, 7] = amplitude * by_second * turned[i];
        dfdp[row, 8] += side * amplitude * (u1[i] - u2[i]);
      }
    }
  }
};

} // namespace autowhirl::rotors
