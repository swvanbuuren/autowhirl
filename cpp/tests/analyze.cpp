// Every bearing, the contact and both rotors for the static analyzer of GCC.
// Compiled only, never run. The analyzer follows each path through the unrolled
// code, and its memory grows with the size of it, up to more than the computer
// has. The Galerkin bearing therefore has the smallest size that contains every
// branch of its template.
#include "kernels.hpp"

#include <autowhirl/integrate.hpp>

using autowhirl::bearings::GalerkinBearing;
using autowhirl::bearings::HybridBearing;
using autowhirl::bearings::LongBearing;
using autowhirl::bearings::ShortBearing;
using autowhirl::bearings::TiltedGalerkinBearing;
using namespace autowhirl::models;

template void derivatives<Symmetric<ShortBearing>>(const double *,
                                                   const double *, double *,
                                                   double *, double *);
template void derivatives<Symmetric<LongBearing>>(const double *,
                                                  const double *, double *,
                                                  double *, double *);
template void derivatives<SymmetricContact<HybridBearing>>(const double *,
                                                           const double *,
                                                           double *, double *,
                                                           double *);
template void derivatives<Symmetric<GalerkinBearing<3, 1>>>(const double *,
                                                            const double *,
                                                            double *, double *,
                                                            double *);
template void rhs<Symmetric<GalerkinBearing<3, 1>>>(const double *,
                                                    const double *, double *);
template void derivatives<Misaligned<ShortBearing>>(const double *,
                                                    const double *, double *,
                                                    double *, double *);
template struct autowhirl::contact::TiltedContact<2>;
template autowhirl::bearings::ForceMoment<double>
TiltedGalerkinBearing<3, 2, 2>::force<double>(
    const autowhirl::bearings::AxisMotion<double> &, const double &,
    const double &);
template struct autowhirl::bearings::TiltedGalerkinBearing<3, 2, 2>;
template struct autowhirl::rotors::TiltedJournals<
    TiltedGalerkinBearing<3, 2, 2>, autowhirl::contact::TiltedContact<2>>;
template std::vector<autowhirl::Interval<Misaligned<ShortBearing>>>
autowhirl::integrate<Misaligned<ShortBearing>>(
    const std::array<double, 10> &, std::span<const double, 10>,
    const autowhirl::IntegrationSettings &);
