"""Start solutions for continuation."""

import math

import numpy as np
import numpy.typing as npt


def short_bearing_equilibrium(
    speed: float, load: float, kappa: float
) -> tuple[float, float]:
    """Return the position in which a symmetric rotor rests on short bearings.

    Each of the two bearings carries half the load, which gives the
    eccentricity ratio and the attitude angle (eq:short-bearing-load).

    Args:
        speed: dimensionless speed, positive.
        load: dimensionless load on the rotor, positive.
        kappa: slenderness of the bearings, radius over length.

    Returns:
        The components of the eccentricity in x and y.
    """

    def capacity(eccentricity: float) -> float:
        square = (1 - eccentricity) * (1 + eccentricity)
        root = math.sqrt(16 * eccentricity**2 + math.pi**2 * square)
        return speed * eccentricity * root / (8 * kappa**2 * square**2)

    # Bisection to the last digit: the capacity rises from zero to infinity.
    low, high = 0.0, 1.0
    while low < (middle := (low + high) / 2) < high:
        if capacity(middle) < load / 2:
            low = middle
        else:
            high = middle
    angle = math.atan2(math.pi * math.sqrt((1 - low) * (1 + low)), 4 * low)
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
