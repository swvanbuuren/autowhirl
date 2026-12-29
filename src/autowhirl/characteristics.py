"""Load capacity, stiffness and damping of the bearings in the steady state."""

import math
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

from autowhirl import _core

type Array = npt.NDArray[np.float64]


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Characteristics:
    """The steady state of a bearing, one row per eccentricity ratio.

    Attributes:
        load: force of the lubricant film.
        position: x and y of the journal, for a load in the negative
            y-direction.
        stiffness: negative derivatives of the force with respect to the
            position. The second axis is the component of the force and the
            third one that of the position.
        damping: the same for the velocity.
    """

    load: Array
    position: Array
    stiffness: Array
    damping: Array


def characteristics(
    bearing: str, eccentricities: npt.ArrayLike, kappa: float
) -> Characteristics:
    """Calculate the steady state of a bearing at the speed 1.

    The bearing is taken from the model of the balanced symmetric rotor
    (eq:symmetric-rotor-motion), whose equations contain the force of one
    bearing itself for the load 2.

    Args:
        bearing: name in the models, such as `galerkin`.
        eccentricities: eccentricity ratios.
        kappa: slenderness R/L.
    """
    model = f'sym-{bearing}-balanced'
    parameters = (1.0, 2.0, 0.0, kappa)

    def steady(eccentricity: float) -> tuple[float, list[float], Array]:
        rates = _core.rhs(model, (0, 0, -eccentricity, 0), parameters)
        across, along = rates[1], rates[3] + 1
        load = math.hypot(across, along)
        # Turn the journal until the force points upwards.
        x, y = np.array([across, -along]) * eccentricity / load
        state = [x, 0.0, y, 0.0]
        return load, state, _core.derivatives(model, state, parameters)[0]

    loads, states, jacobians = zip(
        *(steady(e) for e in np.asarray(eccentricities).tolist()), strict=True
    )
    # Rows of the accelerations, columns of the positions and the velocities.
    jacobian = -np.array(jacobians)[:, [1, 3]]
    return Characteristics(
        load=np.array(loads),
        position=np.array(states)[:, [0, 2]],
        stiffness=jacobian[..., [0, 2]],
        damping=jacobian[..., [1, 3]],
    )
