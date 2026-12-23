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

    Attributes:
        number: AUTO's branch number (BR).
        columns: names of the value columns, e.g. `PAR(1)`, `L2-NORM`.
        points: point numbers along the branch, always positive.
        stable: stability of each point (AUTO's negative point numbers).
        types: AUTO type code of each point (0 for unlabelled points).
        labels: AUTO label of each point (0 for unlabelled points).
        data: values, one row per point and one column per name in `columns`.
    """

    number: int
    columns: tuple[str, ...]
    points: npt.NDArray[np.int64]
    stable: npt.NDArray[np.bool_]
    types: npt.NDArray[np.int64]
    labels: npt.NDArray[np.int64]
    data: npt.NDArray[np.float64]

    def __len__(self) -> int:
        return len(self.points)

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
