// Force and moment of touching asperities for a journal that tilts within its
// bearing. Equation: eq:tilted-contact in
// docs/theory/bearings/galerkin-tilted.md.
#pragma once

#include <array>
#include <cstddef>

#include <autowhirl/bearings/tilted.hpp>
#include <autowhirl/contact/asperity.hpp>

namespace autowhirl::contact {

// The sum over K cross-sections of the contact with an aligned journal.
template <std::size_t K> struct TiltedContact {
  static constexpr std::size_t npar = AsperityContact::npar;

  template <class T> using Parameters = AsperityContact::Parameters<T>;

  struct ForceMomentDerivatives {
    bearings::ForceMoment<double> force{};
    bearings::ForceMomentMatrix position{}, tilt{};
    bearings::ForceMomentMatrix parameters{}; // for c_GW and Lambda
    bearings::ForceMoment<double> friction{}; // for mu_c
  };

  template <class T>
  static bearings::ForceMoment<T> force(const bearings::Vector<T> &position,
                                        const bearings::Vector<T> &tilt,
                                        Parameters<T> par) {
    bearings::ForceMoment<T> result{};
    for (std::size_t k = 0; k < K; ++k) {
      const double z = sections.z[k];
      const auto part = AsperityContact::force<T>(
          {position[0] + z * tilt[0], position[1] + z * tilt[1]}, par);
      for (std::size_t i = 0; i < 2; ++i) {
        result[i] += sections.weight[k] * part[i];
        result[i + 2] += sections.weight[k] * z * part[i];
      }
    }
    return result;
  }

  static ForceMomentDerivatives
  force_derivatives(const bearings::Vector<double> &position,
                    const bearings::Vector<double> &tilt,
                    Parameters<double> par) {
    ForceMomentDerivatives result{};
    for (std::size_t k = 0; k < K; ++k) {
      const double z = sections.z[k];
      const auto part = AsperityContact::force_derivatives(
          {position[0] + z * tilt[0], position[1] + z * tilt[1]}, par);
      // Rows 0 and 1 are the force, 2 and 3 the moment with the arm z.
      for (std::size_t row = 0; row < 4; ++row) {
        const std::size_t i = row % 2;
        const double weight = sections.weight[k] * (row < 2 ? 1.0 : z);
        result.force[row] += weight * part.force[i];
        result.friction[row] += weight * part.friction[i];
        for (std::size_t col = 0; col < 2; ++col) {
          result.position[row][col] += weight * part.position[i][col];
          result.tilt[row][col] += weight * z * part.position[i][col];
          result.parameters[row][col] += weight * part.parameters[i][col];
        }
      }
    }
    return result;
  }

private:
  static constexpr auto sections = bearings::detail::gauss_sections<K>();
};

} // namespace autowhirl::contact
