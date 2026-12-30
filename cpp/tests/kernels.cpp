// The right-hand sides as separate functions, compiled as in the AUTO
// executables, so that tests/test_kernels.py and tools/bench.sh can inspect
// them.
#include "kernels.hpp"

using autowhirl::models::find;

using Short = [:find("sym-short"):];
using Long = [:find("sym-long"):];
using Hybrid = [:find("sym-hybrid"):];
using HybridContact = [:find("sym-hybrid-contact"):];
using Galerkin = [:find("sym-galerkin"):];
using Misaligned = [:find("mis-hybrid-contact"):];
using MisalignedGalerkin = [:find("mis-galerkin-contact"):];

template void rhs<Short>(const double *, const double *, double *);
template void rhs<Long>(const double *, const double *, double *);
template void rhs<Hybrid>(const double *, const double *, double *);
template void rhs<HybridContact>(const double *, const double *, double *);
template void rhs<Galerkin>(const double *, const double *, double *);
template void rhs<Misaligned>(const double *, const double *, double *);
template void rhs<MisalignedGalerkin>(const double *, const double *, double *);
template void derivatives<Short>(const double *, const double *, double *,
                                 double *, double *);
template void derivatives<Long>(const double *, const double *, double *,
                                double *, double *);
template void derivatives<Hybrid>(const double *, const double *, double *,
                                  double *, double *);
template void derivatives<HybridContact>(const double *, const double *,
                                         double *, double *, double *);
template void derivatives<Galerkin>(const double *, const double *, double *,
                                    double *, double *);
template void derivatives<MisalignedGalerkin>(const double *, const double *,
                                              double *, double *, double *);
template void derivatives<Misaligned>(const double *, const double *, double *,
                                      double *, double *);

// The film of a tilted journal, the only kernel with loops.
autowhirl::bearings::ForceMoment<double>
tilted_force(const autowhirl::bearings::AxisMotion<double> &motion,
             double speed, double kappa) {
  return autowhirl::models::TiltedGalerkin::force(motion, speed, kappa);
}

autowhirl::bearings::ForceMomentDerivatives
tilted_derivatives(const autowhirl::bearings::AxisMotion<double> &motion,
                   double speed, double kappa) {
  return autowhirl::models::TiltedGalerkin::force_derivatives(motion, speed,
                                                              kappa);
}
