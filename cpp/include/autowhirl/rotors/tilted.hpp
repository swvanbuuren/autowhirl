// The forces on the journals of a rotor that tilts, if they also tilt within
// their bearings. Equations and labels: docs/theory/rotors/misaligned.md.
#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <span>

#include <autowhirl/bearings/tilted.hpp>
#include <autowhirl/rotors/parts.hpp>

namespace autowhirl::rotors {

// eq:misaligned-rotor-effective. Parameter 17 is beta, the distance between the
// bearings. The numbers 11 to 16 are not used: AUTO stores results there.
template <class Bearing, class Contact> struct TiltedJournals {
  using ContactModel = Contact;
  static constexpr std::size_t npar = 17;
  static constexpr std::size_t shared = shared_parameters<Contact>;
  static constexpr std::size_t states = 8;

  template <class T> using States = std::span<const T, states>;
  template <class T> using Parameters = std::span<const T, npar>;

  // Element [i][j]: component i (x or y) for state or parameter j.
  struct Derivatives {
    bearings::Vector<double> force{};
    std::array<std::array<double, states>, 2> state{};
    std::array<std::array<double, shared>, 2> parameter{};
    bearings::Vector<double> span{}; // for beta
  };

  template <class T>
  static std::array<bearings::Vector<T>, 2> forces(States<T> u,
                                                   Parameters<T> par) {
    const auto motions = axes<T>(u, par);
    std::array<bearings::Vector<T>, 2> result{};
    bearings::Vector<T> moment{};
    for (std::size_t k = 0; k < 2; ++k) {
      auto part = Bearing::template force<T>(motions[k], par[0], par[3]);
      if constexpr (Contact::npar > 0) {
        const auto contact = Contact::template force<T>(
            motions[k].position, motions[k].tilt,
            par.template subspan<4, Contact::npar>());
        for (std::size_t row = 0; row < 4; ++row)
          part[row] += contact[row];
      }
      for (std::size_t i = 0; i < 2; ++i) {
        result[k][i] = part[i];
        moment[i] += part[i + 2] / par[16];
      }
    }
    for (std::size_t i = 0; i < 2; ++i) {
      result[0][i] += moment[i];
      result[1][i] -= moment[i];
    }
    return result;
  }

  // With eq:misaligned-rotor-coupled.
  static std::array<Derivatives, 2> derivatives(States<double> u,
                                                Parameters<double> par) {
    const auto motions = axes<double>(u, par);
    const double inverse = 1.0 / par[16];
    std::array<Derivatives, 2> result{};
    for (std::size_t bearing = 0; bearing < 2; ++bearing) {
      const Rows rows = in_bearing(motions[bearing], bearing, par);
      for (std::size_t i = 0; i < 2; ++i) {
        const Row &force = rows[i];
        const Row &moment = rows[i + 2];
        add(result[bearing], i, force, 1.0);
        add(result[0], i, moment, inverse);
        add(result[1], i, moment, -inverse);
        result[0].span[i] -= inverse * inverse * moment.value;
        result[1].span[i] += inverse * inverse * moment.value;
      }
    }
    return result;
  }

  // eq:misaligned-rotor-end
  static std::array<double, 2> eccentricities(States<double> u,
                                              Parameters<double> par) {
    const auto motions = axes<double>(u, par);
    const auto largest = [](const bearings::AxisMotion<double> &motion) {
      const auto &[x, y] = motion.position;
      const double dx = 0.5 * motion.tilt[0];
      const double dy = 0.5 * motion.tilt[1];
      return std::max(std::hypot(x + dx, y + dy), std::hypot(x - dx, y - dy));
    };
    return {largest(motions[0]), largest(motions[1])};
  }

  static void start(std::span<double, npar> par) { par[16] = 10.0; }

private:
  // eq:misaligned-rotor-tilt
  template <class T>
  static std::array<bearings::AxisMotion<T>, 2> axes(States<T> u,
                                                     Parameters<T> par) {
    const auto change = [&](std::size_t state) {
      return T{(u[state] - u[state + 4]) / par[16]};
    };
    const bearings::Vector<T> tilt{change(0), change(2)};
    const bearings::Vector<T> turn{change(1), change(3)};
    return {{{{u[0], u[2]}, tilt, {u[1], u[3]}, turn},
             {{u[4], u[6]}, tilt, {u[5], u[7]}, turn}}};
  }

  // A component of force or moment in one bearing, with its derivatives for
  // the states and parameters of the rotor.
  struct Row {
    double value{};
    std::array<double, states> state{};
    std::array<double, shared> parameter{};
    double span{};
  };
  using Rows = std::array<Row, 4>;

  static Rows in_bearing(const bearings::AxisMotion<double> &motion,
                         std::size_t bearing, Parameters<double> par) {
    auto film = Bearing::force_derivatives(motion, par[0], par[3]);
    Rows result{};
    if constexpr (Contact::npar > 0) {
      const auto contact =
          Contact::force_derivatives(motion.position, motion.tilt,
                                     par.template subspan<4, Contact::npar>());
      for (std::size_t row = 0; row < 4; ++row) {
        film.force[row] += contact.force[row];
        for (std::size_t i = 0; i < 2; ++i) {
          film.position[row][i] += contact.position[row][i];
          film.tilt[row][i] += contact.tilt[row][i];
          result[row].parameter[4 + i] = contact.parameters[row][i];
        }
        result[row].parameter[6] = contact.friction[row];
      }
    }
    const double inverse = 1.0 / par[16];
    for (std::size_t row = 0; row < 4; ++row) {
      Row &to = result[row];
      to.value = film.force[row];
      to.parameter[0] = film.speed[row];
      to.parameter[3] = film.kappa[row];
      for (std::size_t i = 0; i < 2; ++i) {
        const double by_tilt = inverse * film.tilt[row][i];
        const double by_turn = inverse * film.turn[row][i];
        to.state[2 * i] = by_tilt;
        to.state[2 * i + 1] = by_turn;
        to.state[2 * i + 4] = -by_tilt;
        to.state[2 * i + 5] = -by_turn;
        to.state[4 * bearing + 2 * i] += film.position[row][i];
        to.state[4 * bearing + 2 * i + 1] += film.velocity[row][i];
        to.span -= by_tilt * motion.tilt[i] + by_turn * motion.turn[i];
      }
    }
    return result;
  }

  static void add(Derivatives &to, std::size_t i, const Row &row,
                  double factor) {
    to.force[i] += factor * row.value;
    for (std::size_t j = 0; j < states; ++j)
      to.state[i][j] += factor * row.state[j];
    for (std::size_t j = 0; j < shared; ++j)
      to.parameter[i][j] += factor * row.parameter[j];
    to.span[i] += factor * row.span;
  }
};

} // namespace autowhirl::rotors
