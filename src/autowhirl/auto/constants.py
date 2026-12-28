"""AUTO-07p constants and the constants file (fort.2).

AUTO reads the `key = value` format directly, so the constants file is
written exactly as AUTO's own `c.*` files are. Parameters and start values
given here (`PAR`, `U`) override those set by the model's `stpnt`.
"""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Annotated, Any, Self

from pydantic import BaseModel, ConfigDict, Field, Strict

# Strict scalars: no bools as integers, no strings as numbers.
type Integer = Annotated[int, Strict()]
type Real = Annotated[float, Strict()]
type Text = Annotated[str, Strict()]
# AUTO addresses parameters and variables by index or by name.
type Index = Integer | Text
type Thresholds = tuple[Real, ...] | Real


class Constants(BaseModel):
    """An immutable, validated set of AUTO constants.

    Fields carry AUTO's own names (`NDIM`, `ICP`, `UZSTOP`, ...), in the order
    of AUTO's `c.*` files. Only constants that were set are written, so AUTO
    keeps its defaults for the rest. Unknown names and wrongly typed values
    raise `pydantic.ValidationError` here instead of failing inside AUTO.

    Example:
        >>> c = Constants(NDIM=2, IPS=1, ICP=[1], UZSTOP={1: 0.25})
        >>> c.updated(DS=-0.01).DS
        -0.01
    """

    model_config = ConfigDict(extra='forbid', frozen=True)

    # Names and start values
    dat: Text | None = None
    unames: dict[Integer, Text] | None = None
    parnames: dict[Integer, Text] | None = None
    U: dict[Index, Real] | None = None
    PAR: dict[Index, Real] | None = None
    # Problem
    NDIM: Annotated[Integer, Field(ge=1)] | None = None
    IPS: Integer | None = None
    IRS: Integer | None = None
    ILP: Integer | None = None
    ICP: tuple[Index, ...] | None = None
    # Discretisation
    NTST: Annotated[Integer, Field(ge=1)] | None = None
    NCOL: Annotated[Integer, Field(ge=2, le=7)] | None = None
    IAD: Integer | None = None
    # Bifurcation detection and branch switching
    ISP: Integer | None = None
    ISW: Integer | None = None
    IPLT: Integer | None = None
    NBC: Integer | None = None
    NINT: Integer | None = None
    # Run length and output
    NMX: Annotated[Integer, Field(ge=1)] | None = None
    NPR: Integer | None = None
    MXBF: Integer | None = None
    IID: Integer | None = None
    # Newton and corrector iterations
    ITMX: Integer | None = None
    # Below 3 AUTO enlarges a failed step and can retry forever.
    ITNW: Annotated[Integer, Field(ge=3)] | None = None
    NWTN: Integer | None = None
    JAC: Integer | None = None
    # Tolerances
    EPSL: Real | None = None
    EPSU: Real | None = None
    EPSS: Real | None = None
    # Step size
    DS: Real | None = None
    DSMIN: Annotated[Real, Field(gt=0)] | None = None
    DSMAX: Annotated[Real, Field(gt=0)] | None = None
    IADS: Integer | None = None
    # Bounds
    RL0: Real | None = None
    RL1: Real | None = None
    A0: Real | None = None
    A1: Real | None = None
    # Parameters, weights, user points and stop conditions
    NPAR: Annotated[Integer, Field(ge=1)] | None = None
    THL: dict[Index, Real] | None = None
    THU: dict[Index, Real] | None = None
    UZR: dict[Index, Thresholds] | None = None
    UZSTOP: dict[Index, Thresholds] | None = None
    SP: tuple[Text, ...] | None = None
    STOP: tuple[Text, ...] | None = None
    # Restart bookkeeping
    IBR: Integer | None = None
    LAB: Integer | None = None
    IIS: Integer | None = None

    def updated(self, **changes: object) -> Self:
        """Return a validated copy with some constants changed or added."""
        return self.model_validate(self.values() | changes)

    def values(self) -> dict[str, Any]:
        """Return the constants that were set, in AUTO's order."""
        return self.model_dump(exclude_unset=True)

    def to_text(self) -> str:
        """Return the constants file content, one `key = value` per line."""
        return ''.join(
            f'{key} = {_format(value)}\n'
            for key, value in self.values().items()
        )

    def write(self, path: Path) -> None:
        """Write the constants file, normally `fort.2` in a run directory."""
        path.write_text(self.to_text(), encoding='utf-8')


def _format(value: object) -> str:
    """Format a value as a Python literal, the syntax of AUTO's c-files."""
    match value:
        case Mapping():
            items = ', '.join(
                f'{_format(k)}: {_format(v)}' for k, v in value.items()
            )
            return f'{{{items}}}'
        case Sequence() if not isinstance(value, str):
            return f'[{", ".join(_format(v) for v in value)}]'
        case _:
            return repr(value)
