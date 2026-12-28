// pybind11 module autowhirl._core: the C++ model core for Python.
#include <algorithm>
#include <array>
#include <string>
#include <string_view>
#include <utility>

#include <pybind11/numpy.h>
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include <autowhirl/columns.hpp>
#include <autowhirl/models.hpp>

namespace py = pybind11;

namespace {

template <std::size_t Rows, std::size_t Cols>
py::array_t<double, py::array::f_style> zeros() {
  py::array_t<double, py::array::f_style> matrix({Rows, Cols});
  std::ranges::fill_n(matrix.mutable_data(), Rows * Cols, 0.0);
  return matrix;
}

template <class M> using State = std::array<double, M::ndim>;
template <class M> using Parameters = std::array<double, M::npar>;

struct Rhs {
  template <class M>
  static py::object call(const State<M> &u, const Parameters<M> &par) {
    State<M> f{};
    M::template rhs<double>(u, par, f);
    return py::cast(f);
  }
};

struct Derivatives {
  template <class M>
  static py::object call(const State<M> &u, const Parameters<M> &par) {
    State<M> f{};
    auto dfdu = zeros<M::ndim, M::ndim>();
    auto dfdp = zeros<M::ndim, M::npar>();
    M::derivatives(u, par, f,
                   autowhirl::Columns<M::ndim, M::ndim>(dfdu.mutable_data()),
                   autowhirl::Columns<M::ndim, M::npar>(dfdp.mutable_data()));
    return py::cast(std::pair(std::move(dfdu), std::move(dfdp)));
  }
};

// Calls a function for the model with this name.
template <class Function>
py::object dispatch(const std::string &name, const py::object &u,
                    const py::object &par) {
  template for (constexpr auto model : autowhirl::models::all) {
    using M = [:model.type:];
    constexpr std::string_view known = model.name;
    if (name == known)
      return Function::template call<M>(u.cast<State<M>>(),
                                        par.cast<Parameters<M>>());
  }
  throw py::value_error("unknown model: " + name);
}

} // namespace

PYBIND11_MODULE(_core, m) {
  m.doc() = "C++ model core of autowhirl";
  m.def("rhs", &dispatch<Rhs>, py::arg("model"), py::arg("u"), py::arg("par"),
        "Right-hand side of a model.");
  m.def("derivatives", &dispatch<Derivatives>, py::arg("model"), py::arg("u"),
        py::arg("par"),
        "Derivatives with respect to the states and the parameters.");
}
