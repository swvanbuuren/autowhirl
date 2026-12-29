// pybind11 module autowhirl._core: the C++ model core for Python.
#include <algorithm>
#include <array>
#include <cstddef>
#include <numbers>
#include <string>
#include <string_view>
#include <utility>

#include <pybind11/numpy.h>
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

#include <autowhirl/columns.hpp>
#include <autowhirl/integrate.hpp>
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

// One row per interval, with the numbers that `values` returns for it.
template <std::size_t Cols>
py::array_t<double> table(const auto &intervals, const auto &values) {
  py::array_t<double> result({intervals.size(), Cols});
  auto rows = result.template mutable_unchecked<2>();
  for (std::size_t i = 0; i < intervals.size(); ++i)
    for (std::size_t j = 0; j < Cols; ++j)
      rows(static_cast<py::ssize_t>(i), static_cast<py::ssize_t>(j)) =
          values(intervals[i])[j];
  return result;
}

struct Integrate {
  template <class M>
  static py::object call(const State<M> &u, const Parameters<M> &par,
                         std::size_t skipped, std::size_t recorded,
                         double tolerance, double largest_eccentricity) {
    // The models without unbalance would only double the size of the module.
    if constexpr (autowhirl::Integrable<M>) {
      if constexpr (M::ndim > M::rotor_states) {
        const auto intervals = autowhirl::integrate<M>(
            u, par,
            {.interval = 2.0 * std::numbers::pi / par[0],
             .skipped = skipped,
             .recorded = recorded,
             .tolerance = tolerance,
             .limit = largest_eccentricity});
        using Interval = autowhirl::Interval<M>;
        constexpr std::size_t measures = decltype(Interval::maxima){}.size();
        return py::make_tuple(
            table<M::ndim>(intervals, [](const Interval &i) { return i.end; }),
            table<measures>(intervals,
                            [](const Interval &i) { return i.maxima; }),
            table<2>(intervals, [](const Interval &i) {
              return std::array{i.share, i.growth};
            }));
      }
    }
    throw py::value_error("not a model of a rotor with unbalance");
  }
};

// Calls a function for the model with this name.
template <class Function, class... Options>
py::object dispatch(const std::string &name, const py::object &u,
                    const py::object &par, Options... options) {
  template for (constexpr auto model : autowhirl::models::all) {
    using M = [:model.type:];
    constexpr std::string_view known = model.name;
    if (name == known)
      return Function::template call<M>(u.cast<State<M>>(),
                                        par.cast<Parameters<M>>(), options...);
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
  m.def("integrate",
        &dispatch<Integrate, std::size_t, std::size_t, double, double>,
        py::arg("model"), py::arg("u"), py::arg("par"), py::kw_only(),
        py::arg("skipped"), py::arg("recorded"), py::arg("tolerance"),
        py::arg("largest_eccentricity"),
        "Time integration over many revolutions.");
}
