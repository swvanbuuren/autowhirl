"""C++ model core of autowhirl (pybind11 module, see cpp/python/).

Each model has a right-hand side and its derivatives with respect to the
states and the parameters, both with one row per equation.
"""

from collections.abc import Sequence

import numpy as np
import numpy.typing as npt

type Matrix = npt.NDArray[np.float64]

def ab_rhs(u: Sequence[float], par: Sequence[float]) -> list[float]: ...
def ab_derivatives(
    u: Sequence[float], par: Sequence[float]
) -> tuple[Matrix, Matrix]: ...
def sym_short_rhs(u: Sequence[float], par: Sequence[float]) -> list[float]: ...
def sym_short_derivatives(
    u: Sequence[float], par: Sequence[float]
) -> tuple[Matrix, Matrix]: ...
def sym_short_balanced_rhs(
    u: Sequence[float], par: Sequence[float]
) -> list[float]: ...
def sym_short_balanced_derivatives(
    u: Sequence[float], par: Sequence[float]
) -> tuple[Matrix, Matrix]: ...
