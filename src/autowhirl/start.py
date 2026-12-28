"""Start solutions for continuation."""

import math
from collections.abc import Sequence

import numpy as np
import numpy.typing as npt

from autowhirl import _core


def equilibrium(model: str, parameters: Sequence[float]) -> tuple[float, float]:
    """Return the position in which a balanced symmetric rotor rests.

    Works for every bearing, with and without contact: the total force grows
    with the eccentricity, and turning the position turns the force with it.

    Args:
        model: name of the model without unbalance.
        parameters: its parameters, with a positive speed.

    Returns:
        The components of the eccentricity in x and y.
    """

    def force(eccentricity: float) -> tuple[float, float]:
        """Force of the bearings at the lowest point, relative to the load."""
        rates = _core.rhs(model, (0, 0, -eccentricity, 0), parameters)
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
    return low * math.sin(angle), -low * math.cos(angle)


def resting_orbit(
    position: tuple[float, float], speed: float, points: int
) -> npt.NDArray[np.float64]:
    """Return one revolution of a balanced rotor that rests in a position.

    Without unbalance, the equilibrium together with the unit circle of the
    oscillator is an exact periodic solution of eq:symmetric-rotor-auto. It is
    the start for a continuation in the unbalance.

    Args:
        position: components of the eccentricity in the equilibrium.
        speed: dimensionless speed.
        points: number of time steps in the revolution.

    Returns:
        One row per time: the time and the six states.
    """
    angle = np.linspace(0, 2 * math.pi, points + 1)
    x, y = position
    rest = np.tile([x, 0.0, y, 0.0], (points + 1, 1))
    return np.column_stack((angle / speed, rest, np.sin(angle), np.cos(angle)))
