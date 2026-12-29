// The right-hand sides of the models as separate functions, to inspect or
// analyze them.
#pragma once

#include <span>

#include <autowhirl/models.hpp>

using autowhirl::Columns;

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
