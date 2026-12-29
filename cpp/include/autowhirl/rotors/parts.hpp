// What the rotors have in common: the force on one journal and the oscillator
// that generates the unbalance. Equations and labels:
// docs/theory/rotors/symmetric.md.
#pragma once

#include <algorithm>
#include <array>
#include <cstddef>
#include <span>

#include <autowhirl/bearings/film.hpp>
#include <autowhirl/columns.hpp>

namespace autowhirl::rotors {

// The parameters that all rotors begin with: speed, load, unbalance, kappa,
// and those of the contact.
template <class Contact>
inline constexpr std::size_t shared_parameters = 4 + Contact::npar;

// The force of the lubricant film and the contact on a journal with the states
// eps_x, eps_x', eps_y, eps_y'.
template <class Bearing, class Contact> struct Journal {
  static constexpr std::size_t npar = shared_parameters<Contact>;

  template <class T> using State = std::span<const T, 4>;
  template <class T> using Parameters = std::span<const T, npar>;

  // Element [i][j]: component i (x or y) for state or parameter j. The force
  // does not depend on the load and the unbalance.
  struct Derivatives {
    bearings::Vector<double> force{};
    std::array<std::array<double, 4>, 2> state{};
    std::array<std::array<double, npar>, 2> parameter{};
  };

  template <class T>
  static bearings::Vector<T> force(State<T> u, Parameters<T> par) {
    auto result =
        Bearing::template force<T>({u[0], u[2]}, {u[1], u[3]}, par[0], par[3]);
    if constexpr (Contact::npar > 0) {
      const auto [x, y] = Contact::template force<T>(
          {u[0], u[2]}, par.template last<Contact::npar>());
      result[0] += x;
      result[1] += y;
    }
    return result;
  }

  static Derivatives derivatives(State<double> u, Parameters<double> par) {
    const auto film = Bearing::template force_derivatives<double>(
        {u[0], u[2]}, {u[1], u[3]}, par[0], par[3]);
    Derivatives result{.force = film.force, .state = {}, .parameter = {}};
    template for (constexpr std::size_t i : {0uz, 1uz}) {
      result.state[i] = {film.position[i][0], film.velocity[i][0],
                         film.position[i][1], film.velocity[i][1]};
      result.parameter[i][0] = film.speed[i];
      result.parameter[i][3] = film.kappa[i];
    }
    if constexpr (Contact::npar > 0) {
      const auto contact = Contact::force_derivatives(
          {u[0], u[2]}, par.template last<Contact::npar>());
      template for (constexpr std::size_t i : {0uz, 1uz}) {
        result.force[i] += contact.force[i];
        result.state[i][0] += contact.position[i][0];
        result.state[i][2] += contact.position[i][1];
        result.parameter[i][4] = contact.parameters[i][0];
        result.parameter[i][5] = contact.parameters[i][1];
        result.parameter[i][6] = contact.friction[i];
      }
    }
    return result;
  }
};

// Valid values for these parameters.
template <class Contact>
void start_parameters(std::span<double, shared_parameters<Contact>> par) {
  std::ranges::copy(std::array{1.0, 1.0, 0.0, 0.5}, par.begin());
  if constexpr (Contact::npar > 0)
    std::ranges::copy(std::array{30.0, 50.0, 0.0}, par.begin() + 4);
}

// The last two rows of eq:symmetric-rotor-auto, for the last two states.
template <class T, std::size_t N>
void oscillate(std::span<const T, N> u, const T &speed, std::span<T, N> f) {
  const T &sine = u[N - 2];
  const T &cosine = u[N - 1];
  const T growth = 1.0 - (sine * sine + cosine * cosine);
  f[N - 2] = sine * growth + speed * cosine;
  f[N - 1] = cosine * growth - speed * sine;
}

template <std::size_t N, std::size_t P>
void oscillate_derivatives(std::span<const double, N> u, double speed,
                           Columns<N, N> dfdu, Columns<N, P> dfdp) {
  const double sine = u[N - 2];
  const double cosine = u[N - 1];
  dfdu[N - 2, N - 2] = 1.0 - 3.0 * sine * sine - cosine * cosine;
  dfdu[N - 2, N - 1] = speed - 2.0 * sine * cosine;
  dfdu[N - 1, N - 2] = -speed - 2.0 * sine * cosine;
  dfdu[N - 1, N - 1] = 1.0 - sine * sine - 3.0 * cosine * cosine;
  dfdp[N - 2, 0] = cosine;
  dfdp[N - 1, 0] = -sine;
}

} // namespace autowhirl::rotors
