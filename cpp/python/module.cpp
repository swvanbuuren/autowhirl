// pybind11 module autowhirl._core: the C++ model core for Python.
#include <array>

#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include <autowhirl/models/ab.hpp>

namespace py = pybind11;

namespace {

std::array<double, 2> ab_rhs(const std::array<double, 2> &u,
                             const std::array<double, 3> &par) {
  std::array<double, 2> f{};
  autowhirl::models::AB::rhs<double>(u, par, f);
  return f;
}

} // namespace

PYBIND11_MODULE(_core, m) {
  m.doc() = "C++ model core of autowhirl";
  m.def("ab_rhs", &ab_rhs, py::arg("u"), py::arg("par"),
        "Right-hand side of the AUTO 'ab' demo model, for tests.");
}
