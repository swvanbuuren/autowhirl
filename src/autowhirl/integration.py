"""Motions that AUTO cannot follow, by integration in time.

Where no motion that AUTO found is stable, the rotor performs another one: a
quasi-periodic or chaotic motion, or a periodic one of a longer period. The
method is described in docs/numerics/integration.md.
"""

import logging
import math
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Self

import numpy as np
import numpy.typing as npt

from autowhirl import _core
from autowhirl.branch import Solution

_LOG = logging.getLogger(__name__)

# Added to a state before each integration. Without it, a rotor that tilts
# would keep a motion in which both journals are alike, also an unstable one.
_DISTURBANCE = 1e-3
# Part of the recorded revolutions in which the deviation turns into the
# direction that grows fastest.
_ALIGNMENT = 0.2
_LONGEST_PERIOD = 32
# A motion that visits several bands in turn is found if their number divides
# this one: 2, 3, 4, 6, 8, 12 or 24.
_BANDS = 24
_SMALLEST_SPACING = 0.01


class MotionType(StrEnum):
    """What the rotor does at one speed."""

    PERIODIC = 'periodic'
    QUASI_PERIODIC = 'quasi-periodic'
    CHAOTIC = 'chaotic'
    WALL = 'wall'  # it reaches the largest eccentricity ratio


@dataclass(frozen=True, slots=True, kw_only=True)
class IntegrationSettings:
    """Numerical settings, chosen with `mise run accuracy:integration`.

    Attributes:
        speeds: largest number of speeds in a gap, in each direction.
        skipped: revolutions for the transient at each speed.
        recorded: revolutions after it.
        tolerance: tolerance of a step.
        exponent: a motion whose Lyapunov exponent is closer to zero than this
            is quasi-periodic.
        repetition: largest difference between two states that are the same.
    """

    speeds: int = 25
    skipped: int = 300
    recorded: int = 300
    tolerance: float = 1e-6
    exponent: float = 0.02
    repetition: float = 1e-3


@dataclass(frozen=True, slots=True, kw_only=True)
class System:
    """A model with unbalance and its parameters.

    Attributes:
        model: name of the model.
        parameters: its parameters; the first one, the speed, is replaced.
        names: names of its measures.
        largest_eccentricity: eccentricity ratio at which a motion counts as
            one that reaches the wall.
    """

    model: str
    parameters: tuple[float, ...]
    names: tuple[str, ...]
    largest_eccentricity: float

    def integrate(
        self,
        state: npt.NDArray[np.float64],
        speed: float,
        settings: IntegrationSettings,
    ) -> tuple[npt.NDArray[np.float64], ...]:
        """Integrate from a state at the angle 0 of the unbalance.

        Returns the state, the measures and the growth of a deviation (its
        logarithm) for each revolution. There are fewer revolutions if the
        motion reaches the largest eccentricity ratio.
        """
        disturbed = state.copy()
        disturbed[1] += _DISTURBANCE
        sections, maxima, others = _core.integrate(
            self.model,
            disturbed.tolist(),
            (speed, *self.parameters[1:]),
            skipped=settings.skipped,
            recorded=settings.recorded,
            tolerance=settings.tolerance,
            largest_eccentricity=self.largest_eccentricity,
        )
        # The conical share is the last measure, if the model has it.
        measures = np.hstack((maxima, others[:, :1]))[:, : len(self.names)]
        return sections, measures, others[:, 1]


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Gap:
    """A range of speeds in which no motion of AUTO is stable.

    Attributes:
        first: lowest speed.
        last: highest speed.
        below: the solution that loses its stability at the lowest speed.
        above: that at the highest speed, if a motion is stable above it.
    """

    first: float
    last: float
    below: Solution
    above: Solution | None

    def speeds(self, most: int, *, rising: bool) -> npt.NDArray[np.float64]:
        """Return equally spaced speeds within the gap, in their order.

        The falling ones lie between the rising ones.
        """
        width = self.last - self.first
        count = min(math.ceil(width / _SMALLEST_SPACING), most)
        offset = 0.25 if rising else 0.75
        speeds = self.first + width * (np.arange(count) + offset) / count
        return speeds if rising else speeds[::-1]


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Motions:
    """The motions found by integration, one row per speed and direction.

    Attributes:
        speeds: the speeds.
        rising: whether the start was the motion at the next lower speed.
        types: a `MotionType` for each.
        periods: revolutions after which a periodic motion repeats itself, or
            0 if this is not known.
        exponents: largest Lyapunov exponent per revolution.
        sections: states of the rotor after each revolution.
        names: names of the measures, as in the columns of a `Branch`.
        measures: their values for each revolution, one column per name.
    """

    speeds: npt.NDArray[np.float64]
    rising: npt.NDArray[np.bool_]
    types: npt.NDArray[np.str_]
    periods: npt.NDArray[np.int64]
    exponents: npt.NDArray[np.float64]
    sections: npt.NDArray[np.float32]
    names: npt.NDArray[np.str_]
    measures: npt.NDArray[np.float32]

    def __getitem__(self, name: str) -> npt.NDArray[np.float32]:
        """Return a measure, one column per revolution."""
        return self.measures[..., self.names.tolist().index(name)]

    def save(self, path: Path) -> None:
        """Store the motions in a file of NumPy."""
        np.savez_compressed(path, **{n: getattr(self, n) for n in self._names})

    @classmethod
    def read(cls, path: Path) -> Self:
        """Read a stored file."""
        with np.load(path) as stored:
            return cls(**{name: stored[name] for name in cls._names})

    _names = (
        'speeds', 'rising', 'types', 'periods', 'exponents', 'sections',
        'names', 'measures',
    )  # fmt: skip


def motion_name(kind: str, period: int) -> str:
    """Return the name of a motion for a plot or a message."""
    return f'period {period}' if period else str(kind)


def band_starts(values: npt.NDArray[np.floating]) -> npt.NDArray[np.intp]:
    """Return where the sorted values of a motion begin a further band.

    Chaotic and quasi-periodic motions can consist of separate bands that are
    visited in turn. Values far from the others are not a band of their own.

    Args:
        values: a measure for each revolution, in the order of time.
    """
    parts = [values[i::_BANDS] for i in range(_BANDS)]
    lows, highs = np.array(sorted((p.min(), p.max()) for p in parts)).T
    separate = lows[1:] > np.maximum.accumulate(highs)[:-1]
    return np.searchsorted(np.sort(values), lows[1:][separate])


def classify(
    sections: npt.NDArray[np.float64],
    exponent: float,
    settings: IntegrationSettings,
) -> tuple[MotionType, int]:
    """Return the type of a motion and its period in revolutions.

    Args:
        sections: states after each revolution, one row each.
        exponent: largest Lyapunov exponent per revolution.
        settings: the limits.
    """
    half = len(sections) // 2
    for period in range(1, _LONGEST_PERIOD + 1):
        change = sections[half + period :] - sections[half:-period]
        if np.abs(change).max() < settings.repetition:
            return MotionType.PERIODIC, period
    if exponent > settings.exponent:
        return MotionType.CHAOTIC, 0
    if exponent < -settings.exponent:
        return MotionType.PERIODIC, 0
    return MotionType.QUASI_PERIODIC, 0


def fill_gaps(
    system: System, gaps: Sequence[Gap], settings: IntegrationSettings
) -> Motions:
    """Integrate at speeds in each gap, with rising and with falling speed.

    Each integration starts from the last state at the previous speed, and the
    first one from the solution of AUTO at the end of the gap. If no motion is
    stable above a gap, the falling speeds start from the last rising one.
    """
    motions = []
    for gap in gaps:
        _LOG.info('\nintegration from %.5f to %.5f', gap.first, gap.last)
        state = _start(gap.below)
        for rising in (True, False):
            if not rising and gap.above:
                state = _start(gap.above)
            for speed in gap.speeds(settings.speeds, rising=rising).tolist():
                sections, measures, growth = system.integrate(
                    state, speed, settings
                )
                if len(sections) < settings.recorded:
                    kind, period, exponent = MotionType.WALL, 0, math.nan
                    sections = np.full((settings.recorded, len(state)), np.nan)
                    measures = np.full(
                        (settings.recorded, len(system.names)), np.nan
                    )
                else:
                    state = sections[-1]
                    aligned = round(_ALIGNMENT * settings.recorded)
                    exponent = float(growth[aligned:].mean())
                    kind, period = classify(
                        sections[:, :-2], exponent, settings
                    )
                _LOG.info('  speed %8.5f  %s', speed, motion_name(kind, period))
                motions.append(
                    (
                        speed, rising, kind, period, exponent,
                        sections[:, :-2], measures,
                    )
                )  # fmt: skip
    columns = list(zip(*motions, strict=True))
    return Motions(
        speeds=np.array(columns[0], np.float64),
        rising=np.array(columns[1], np.bool_),
        types=np.array(columns[2], np.str_),
        periods=np.array(columns[3], np.int64),
        exponents=np.array(columns[4], np.float64),
        sections=np.array(columns[5], np.float32),
        names=np.array(system.names, np.str_),
        measures=np.array(columns[6], np.float32),
    )


def _start(solution: Solution) -> npt.NDArray[np.float64]:
    """Return a state of a solution, at the angle 0 of the unbalance."""
    state = solution.states[np.argmax(solution.states[:, -1])].copy()
    state[-2:] = 0, 1
    return state
