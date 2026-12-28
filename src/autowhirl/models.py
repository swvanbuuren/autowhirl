"""The rotor-bearing models and the names of their quantities."""

from dataclasses import dataclass

# AUTO's parameter numbers, equal for all models. Those of the contact exist
# only in the models with contact.
SPEED, LOAD, UNBALANCE, KAPPA = 1, 2, 3, 4
CONTACT_COEFFICIENT, CLEARANCE, FRICTION = 5, 6, 7
PERIOD, TORUS_ANGLE, ECCENTRICITY = 11, 12, 13

# Names of the parameters in AUTO's files, and so of the columns of a `Branch`.
# The eccentricity ratio is the largest one of an orbit.
PARAMETER_NAMES = frozendict(
    {SPEED: 'speed', UNBALANCE: 'unbalance', ECCENTRICITY: 'eccentricity'}
)


@dataclass(frozen=True, slots=True, kw_only=True)
class Model:
    """A rotor with its bearings.

    Attributes:
        name: name of the model, which its AUTO executables begin with.
        title: description for plots and messages.
    """

    name: str
    title: str

    def executable(self, *, contact: bool, balanced: bool = False) -> str:
        """Return the name of the AUTO executable of a variant.

        Args:
            contact: with asperity contact.
            balanced: without unbalance.
        """
        return (
            self.name
            + ('-contact' if contact else '')
            + ('-balanced' if balanced else '')
        )


MODELS = frozendict(
    {
        f'sym-{bearing}': Model(
            name=f'sym-{bearing}',
            title=f'Symmetric rotor on {bearing} bearings',
        )
        for bearing in ('short', 'long', 'hybrid')
    }
)
