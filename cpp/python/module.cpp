// pybind11 module autowhirl._core: the C++ model core for Python.
#include <algorithm>
#include <array>
#include <string>
#include <utility>

#include <pybind11/numpy.h>
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include <autowhirl/columns.hpp>
#include <autowhirl/models/ab.hpp>
#include <autowhirl/rotors/symmetric.hpp>

namespace py = pybind11;

namespace {

template <std::size_t Rows, std::size_t Cols>
py::array_t<double, py::array::f_style> zeros() {
  py::array_t<double, py::array::f_style> matrix({Rows, Cols});
  std::ranges::fill_n(matrix.mutable_data(), Rows * Cols, 0.0);
  return matrix;
}

// Functions <name>_rhs and <name>_derivatives.
template <class M> void bind_model(py::module_ &m, const std::string &name) {
  using State = std::array<double, M::ndim>;
  using Parameters = std::array<double, M::npar>;
  m.def((name + "_rhs").c_str(),
        [](const State &u, const Parameters &par) {
          State f{};
          M::template rhs<double>(u, par, f);
          return f;
        },
        py::arg("u"), py::arg("par"), "Right-hand side of the model.");
  m.def((name + "_derivatives").c_str(),
        [](const State &u, const Parameters &par) {
          State f{};
          auto dfdu = zeros<M::ndim, M::ndim>();
          auto dfdp = zeros<M::ndim, M::npar>();
          M::derivatives(
              u, par, f,
              autowhirl::Columns<M::ndim, M::ndim>(dfdu.mutable_data()),
              autowhirl::Columns<M::ndim, M::npar>(dfdp.mutable_data()));
          return std::pair(std::move(dfdu), std::move(dfdp));
        },
        py::arg("u"), py::arg("par"),
        "Derivatives with respect to the states and the parameters.");
}

} // namespace

PYBIND11_MODULE(_core, m) {
  m.doc() = "C++ model core of autowhirl";
  bind_model<autowhirl::models::AB>(m, "ab");
  bind_model<autowhirl::rotors::SymmetricShort>(m, "sym_short");
  bind_model<autowhirl::rotors::SymmetricShortBalanced>(m,
                                                        "sym_short_balanced");
}
