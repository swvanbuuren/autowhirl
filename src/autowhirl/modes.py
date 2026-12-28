"""Modes of the rotor: does it move in parallel, or does it tilt?

The conical share (eq:conical-share) is 0 if both journals move alike, and 1 if
they move in opposite directions. It holds for periodic motions, where AUTO
calculates it, and for the whirl that begins at a Hopf point, where it follows
from the eigenvector.
"""

import numpy as np
import numpy.typing as npt

from autowhirl import _core


def mode_name(conical_share: float) -> str:
    """Return the name of the mode that dominates."""
    return 'conical' if conical_share > 0.5 else 'cylindrical'


def hopf_share(
    model: str,
    state: npt.NDArray[np.float64],
    parameters: npt.NDArray[np.float64],
) -> float:
    """Return the conical share of the whirl that begins at a Hopf point.

    Args:
        model: name of a balanced model with two journals.
        state: the equilibrium.
        parameters: the parameters of the model.
    """
    dfdu, _ = _core.derivatives(model, state.tolist(), parameters.tolist())
    values, vectors = np.linalg.eig(dfdu)
    oscillating = np.where(values.imag == 0, np.inf, np.abs(values.real))
    critical = np.argmin(oscillating)
    first, second = vectors[:, critical].reshape(2, 4)[:, 1::2]
    return float(
        np.sum(np.abs(first - second) ** 2)
        / (2 * np.sum(np.abs(first) ** 2 + np.abs(second) ** 2))
    )
