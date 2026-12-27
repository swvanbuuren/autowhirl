"""Branches of solutions computed by AUTO-07p."""

from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

# AUTO's point type codes, as in AUTO's python/auto/parseB.py.
TYPE_NAMES = frozendict(
    {
        0: '',
        1: 'BP',
        -1: 'BT',
        2: 'LP',
        -2: 'CP',
        3: 'HB',
        -3: 'ZH',
        -32: 'GH',
        4: 'RG',
        -4: 'UZ',
        5: 'LP',
        -5: 'R1',
        6: 'BP',
        -6: 'R2',
        7: 'PD',
        -7: 'R3',
        8: 'TR',
        -8: 'R4',
        9: 'EP',
        -9: 'MX',
        23: 'LTR',
        28: 'LPD',
        77: 'PTR',
        88: 'TTR',
    }
)
# Two-digit codes that keep both digits; the rest reduce to the last digit.
_TWO_DIGIT = frozendict({
    28: 28, 78: 28, 23: 23, 83: 23, 77: 77, 87: 77, -32: -32, 88: 88,
})  # fmt: skip


def type_name(code: int) -> str:
    """Translate an AUTO point type code into its short name (LP, HB, ...)."""
    if code in _TWO_DIGIT:
        code = _TWO_DIGIT[code]
    elif code >= 0:
        code %= 10
    else:
        code = -(-code % 10)
    return TYPE_NAMES.get(code, f'?{code}')


@dataclass(frozen=True, slots=True, kw_only=True)
class SpecialPoint:
    """A labelled point on a branch: a bifurcation, user point or end point."""

    type: str
    label: int
    index: int
    values: dict[str, float]


# eq=False: comparing NumPy arrays with == gives arrays, not a bool.
@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Branch:
    """One branch from an AUTO branch file (`fort.7` or `b.*`).

    The points are in the order in which AUTO computed them. Index `i` is
    AUTO's point `i + 1`, also beyond 9999, where AUTO starts again at 1.

    Attributes:
        number: AUTO's branch number (BR), without its sign.
        periodic: whether the solutions are periodic orbits (negative BR).
        columns: names of the value columns, e.g. `PAR(1)`, `MAX U(1)`.
        stable: stability of each point, or None if AUTO did not compute it.
        types: AUTO type code of each point (0 for unlabelled points).
        labels: AUTO label of each point (0 for unlabelled points).
        data: values, one row per point and one column per name in `columns`.
    """

    number: int
    periodic: bool
    columns: tuple[str, ...]
    stable: npt.NDArray[np.bool_] | None
    types: npt.NDArray[np.int64]
    labels: npt.NDArray[np.int64]
    data: npt.NDArray[np.float64]

    def __len__(self) -> int:
        return len(self.data)

    def __getitem__(self, column: str) -> npt.NDArray[np.float64]:
        """Return one value column by name, e.g. `branch['PAR(1)']`."""
        return self.data[:, self.columns.index(column)]

    def special_points(self) -> list[SpecialPoint]:
        """Return the labelled points in branch order."""
        return [
            SpecialPoint(
                type=type_name(int(self.types[i])),
                label=int(self.labels[i]),
                index=int(i),
                values=dict(
                    zip(self.columns, self.data[i].tolist(), strict=True)
                ),
            )
            for i in np.flatnonzero(self.labels)
        ]


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Solution:
    """A labelled solution from an AUTO solution file (`fort.8` or `s.*`).

    Attributes:
        branch: AUTO's branch number, without its sign.
        label: the label, as in `SpecialPoint.label`.
        type: the point type, as in `SpecialPoint.type`.
        time: time divided by the period, from 0 to 1; a single 0 for an
            equilibrium.
        states: one row per time and one column per state.
        parameters: all parameters; `PAR(1)` is `parameters[0]`.
    """

    branch: int
    label: int
    type: str
    time: npt.NDArray[np.float64]
    states: npt.NDArray[np.float64]
    parameters: npt.NDArray[np.float64]


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Spectrum:
    """The eigenvalues or Floquet multipliers of one point on a branch.

    Attributes:
        index: index of the point in its `Branch`.
        stable: how many of them AUTO counts as stable.
        values: the eigenvalues or multipliers.
    """

    index: int
    stable: int
    values: npt.NDArray[np.complex128]
