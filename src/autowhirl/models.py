"""The rotor-bearing models and the names of their quantities."""

from collections.abc import Callable
from dataclasses import dataclass

from autowhirl.start import short_bearing_equilibrium

# AUTO's parameter numbers, equal for all models.
SPEED, LOAD, UNBALANCE, KAPPA, PERIOD, ECCENTRICITY = 1, 2, 3, 4, 11, 13

# Names of the parameters in AUTO's files, and so of the columns of a `Branch`.
# The eccentricity ratio is the largest one of an orbit.
PARAMETER_NAMES = frozendict(
    {SPEED: 'speed', UNBALANCE: 'unbalance', ECCENTRICITY: 'eccentricity'}
)


@dataclass(frozen=True, slots=True, kw_only=True)
class Model:
    """A rotor with its bearings.

    Attributes:
        name: name of the AUTO executable, which includes the unbalance; the
            one without unbalance has the suffix `-balanced`.
        title: description for plots and messages.
        equilibrium: position of the balanced rotor at rest, as a function of
            speed, load and slenderness.
    """

    name: str
    title: str
    equilibrium: Callable[[float, float, float], tuple[float, float]]

    @property
    def balanced(self) -> str:
        """Name of the AUTO executable without unbalance."""
        return f'{self.name}-balanced'


MODELS = frozendict(
    {
        'sym-short': Model(
            name='sym-short',
            title='Symmetric rotor on short bearings',
            equilibrium=short_bearing_equilibrium,
        )
    }
)
