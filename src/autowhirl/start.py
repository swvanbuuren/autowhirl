"""Start solutions for continuation."""

import math
from collections.abc import Sequence

import numpy as np
import numpy.typing as npt

from autowhirl import _core


def equilibrium(
    model: str, parameters: Sequence[float], *, journals: int = 1
) -> list[float]:
    """Return the state in which a balanced rotor rests.

    All journals have the same position, because the bearings are equal and the
    rotor is symmetric. Works for every bearing, with and without contact: the
    total force grows with the eccentricity, and turning the position turns the
    force with it.

    Args:
        model: name of the model without unbalance.
        parameters: its parameters, with a positive speed.
        journals: number of journals of the model.
    """

    def force(eccentricity: float) -> tuple[float, float]:
        """Force of the bearings at the lowest point, relative to the load."""
        state = (0, 0, -eccentricity, 0) * journals
        rates = _core.rhs(model, state, parameters)
        return rates[1], rates[3] + 1

    # Bisection to the last digit.
    low, high = 0.0, 1.0
    while low < (middle := (low + high) / 2) < high:
        if math.hypot(*force(middle)) < 1:
            low = middle
        else:
            high = middle
    # Turn the force until it points upwards.
    angle = math.atan2(*force(low))
    return [low * math.sin(angle), 0.0, -low * math.cos(angle), 0.0] * journals


def resting_orbit(
    state: Sequence[float], speed: float, points: int
) -> npt.NDArray[np.float64]:
    """Return one revolution of a balanced rotor that rests.

    Without unbalance, the equilibrium together with the unit circle of the
    oscillator is an exact periodic solution of eq:symmetric-rotor-auto and
    eq:misaligned-rotor-auto. It is the start for a continuation in the
    unbalance.

    Args:
        state: the equilibrium.
        speed: dimensionless speed.
        points: number of time steps in the revolution.

    Returns:
        One row per time: the time, the state and the oscillator.
    """
    angle = np.linspace(0, 2 * math.pi, points + 1)
    rest = np.tile(state, (points + 1, 1))
    return np.column_stack((angle / speed, rest, np.sin(angle), np.cos(angle)))
