// The right-hand sides as separate functions, compiled as in the AUTO
// executables, so that tests/test_kernels.py and tools/bench.sh can inspect
// them.
#include <autowhirl/models.hpp>

using autowhirl::Columns;
using autowhirl::models::find;

template <class M> void rhs(const double *u, const double *par, double *f) {
  M::template rhs<double>(std::span<const double, M::ndim>(u, M::ndim),
                          std::span<const double, M::npar>(par, M::npar),
                          std::span<double, M::ndim>(f, M::ndim));
}

template <class M>
void derivatives(const double *u, const double *par, double *f, double *dfdu,
                 double *dfdp) {
  M::derivatives(std::span<const double, M::ndim>(u, M::ndim),
                 std::span<const double, M::npar>(par, M::npar),
                 std::span<double, M::ndim>(f, M::ndim),
                 Columns<M::ndim, M::ndim>(dfdu),
                 Columns<M::ndim, M::npar>(dfdp));
}

using Short = [:find("sym-short"):];
using Long = [:find("sym-long"):];
using Hybrid = [:find("sym-hybrid"):];
using HybridContact = [:find("sym-hybrid-contact"):];
using Misaligned = [:find("mis-hybrid-contact"):];

template void rhs<Short>(const double *, const double *, double *);
template void rhs<Long>(const double *, const double *, double *);
template void rhs<Hybrid>(const double *, const double *, double *);
template void rhs<HybridContact>(const double *, const double *, double *);
template void rhs<Misaligned>(const double *, const double *, double *);
template void derivatives<Short>(const double *, const double *, double *,
                                 double *, double *);
template void derivatives<Long>(const double *, const double *, double *,
                                double *, double *);
template void derivatives<Hybrid>(const double *, const double *, double *,
                                  double *, double *);
template void derivatives<HybridContact>(const double *, const double *,
                                         double *, double *, double *);
template void derivatives<Misaligned>(const double *, const double *, double *,
                                      double *, double *);
