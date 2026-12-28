// The kernels as separate functions, compiled as in the AUTO executables, so
// that tools/check_kernels.sh and tools/bench.sh can inspect them.
#include <autowhirl/rotors/symmetric.hpp>

using autowhirl::Columns;
using autowhirl::bearings::ForceDerivatives;
using autowhirl::bearings::ShortBearing;
using autowhirl::bearings::Vector;
using Rotor = autowhirl::rotors::SymmetricShort;

extern "C" {

void kernel_short_force(const Vector<double> &position,
                        const Vector<double> &velocity, double speed,
                        double kappa, Vector<double> &force) {
  force = ShortBearing::force(position, velocity, speed, kappa);
}

void kernel_short_derivatives(const Vector<double> &position,
                              const Vector<double> &velocity, double speed,
                              double kappa, ForceDerivatives<double> &result) {
  result = ShortBearing::force_derivatives(position, velocity, speed, kappa);
}

void kernel_sym_short_rhs(const double *u, const double *par, double *f) {
  Rotor::rhs<double>(std::span<const double, Rotor::ndim>(u, Rotor::ndim),
                     std::span<const double, Rotor::npar>(par, Rotor::npar),
                     std::span<double, Rotor::ndim>(f, Rotor::ndim));
}

void kernel_sym_short_derivatives(const double *u, const double *par, double *f,
                                  double *dfdu, double *dfdp) {
  Rotor::derivatives(std::span<const double, Rotor::ndim>(u, Rotor::ndim),
                     std::span<const double, Rotor::npar>(par, Rotor::npar),
                     std::span<double, Rotor::ndim>(f, Rotor::ndim),
                     Columns<Rotor::ndim, Rotor::ndim>(dfdu),
                     Columns<Rotor::ndim, Rotor::npar>(dfdp));
}

} // extern "C"
