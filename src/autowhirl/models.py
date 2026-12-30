"""The rotor-bearing models and the names of their quantities."""

from collections.abc import Mapping
from dataclasses import dataclass

# AUTO's parameter numbers, equal for all models. Those of the contact exist
# only in the models with contact, and those of the tilt only in the models of
# the misaligned rotor. The distance between the bearings is needed only for the
# film of a tilted journal; its number follows those of AUTO's results.
SPEED, LOAD, UNBALANCE, KAPPA = 1, 2, 3, 4
CONTACT_COEFFICIENT, CLEARANCE, FRICTION = 5, 6, 7
PHASE, TILT_RESPONSE, INERTIA_RATIO = 8, 9, 10
PERIOD, TORUS_ANGLE = 11, 12
ECCENTRICITY, ECCENTRICITY_1, ECCENTRICITY_2, CONICAL_SHARE = 13, 14, 15, 16
SPAN = 17

# Names of the parameters in AUTO's files, and so of the columns of a `Branch`.
# The eccentricity ratio is the largest one of an orbit, and of both journals.
PARAMETER_NAMES = frozendict(
    {
        SPEED: 'speed',
        UNBALANCE: 'unbalance',
        ECCENTRICITY: 'eccentricity',
        ECCENTRICITY_1: 'eccentricity1',
        ECCENTRICITY_2: 'eccentricity2',
        CONICAL_SHARE: 'conical_share',
    }
)


@dataclass(frozen=True, slots=True, kw_only=True)
class Model:
    """A rotor with its bearings.

    Attributes:
        name: name of the model, which its AUTO executables begin with.
        title: description for plots and messages.
        journals: number of journals that move independently.
        largest_eccentricity: eccentricity ratio up to which the bearing model
            is valid, also with contact.
        measures: AUTO's numbers of what is stored of each solution, next to
            the largest eccentricity ratio.
        panels: what the bifurcation diagram shows, a panel for each: column
            of the `Branch` and axis label.
        tilted_film: whether the film of a journal that tilts within its bearing
            can be calculated.
    """

    name: str
    title: str
    journals: int
    largest_eccentricity: float
    measures: tuple[int, ...] = ()
    panels: Mapping[str, str]
    tilted_film: bool = False

    @property
    def states(self) -> int:
        """Number of states of the rotor, without the unbalance."""
        return 4 * self.journals

    def executable(
        self, *, tilted: bool, contact: bool, balanced: bool = False
    ) -> str:
        """Return the name of the AUTO executable of a variant.

        Args:
            tilted: with the film of a tilted journal.
            contact: with asperity contact.
            balanced: without unbalance.
        """
        return (
            self.name
            + ('-tilted' if tilted else '')
            + ('-contact' if contact else '')
            + ('-balanced' if balanced else '')
        )


# How titles write the names.
BEARINGS = frozendict(
    {
        'short': 'short',
        'long': 'long',
        'hybrid': 'hybrid',
        'galerkin': 'Galerkin',
    }
)
# Closer to the wall the harmonics are too few (docs/numerics/accuracy.md).
_LARGEST_ECCENTRICITY = frozendict({'galerkin': 0.995})

MODELS = frozendict(
    {
        f'sym-{bearing}': Model(
            name=f'sym-{bearing}',
            title=f'Symmetric rotor on {adjective} bearings',
            journals=1,
            largest_eccentricity=_LARGEST_ECCENTRICITY.get(bearing, 1.0),
            panels=frozendict({'eccentricity': 'Eccentricity ratio ε'}),
        )
        for bearing, adjective in BEARINGS.items()
    }
    | {
        f'mis-{bearing}': Model(
            name=f'mis-{bearing}',
            title=f'Misaligned rotor on {adjective} bearings',
            journals=2,
            largest_eccentricity=_LARGEST_ECCENTRICITY.get(bearing, 1.0),
            measures=(ECCENTRICITY_1, ECCENTRICITY_2, CONICAL_SHARE),
            panels=frozendict(
                {
                    'eccentricity1': 'Bearing 1: ε₁',
                    'eccentricity2': 'Bearing 2: ε₂',
                    'conical_share': 'Conical share',
                }
            ),
            tilted_film=bearing == 'galerkin',
        )
        for bearing, adjective in BEARINGS.items()
    }
)


def parameter_list(parameters: Mapping[int, float]) -> list[float]:
    """Return all parameters of a model from those with a value.

    Args:
        parameters: values by AUTO's numbers, including the last one.
    """
    return [parameters.get(i, 0.0) for i in range(1, max(parameters) + 1)]
