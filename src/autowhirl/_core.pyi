"""C++ model core of autowhirl (pybind11 module, see cpp/python/).

The models are those of `cpp/include/autowhirl/models.hpp`, with the name of
their AUTO executable without `auto-`.
"""

from collections.abc import Sequence

import numpy as np
import numpy.typing as npt

type Matrix = npt.NDArray[np.float64]

def rhs(model: str, u: Sequence[float], par: Sequence[float]) -> list[float]:
    """Return the right-hand side of the equations."""

def derivatives(
    model: str, u: Sequence[float], par: Sequence[float]
) -> tuple[Matrix, Matrix]:
    """Return the derivatives with respect to the states and the parameters.

    Both have one row per equation.
    """
