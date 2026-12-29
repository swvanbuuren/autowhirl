"""Stability maps: bifurcations as curves in the plane of speed and unbalance.

A map belongs to one load. It begins with the motions for the unbalances of a
study, and with the motion of period 1 at the last speed and any unbalance: it
has folds that do not show if only the speed changes. AUTO then follows
each bifurcation that it finds there with the speed and the unbalance as free
parameters. The result directory holds:

- `map.json`: the study and the names of the curves;
- one directory per unbalance, as for a study (see `autowhirl.study`);
- `unbalance/`: the AUTO run with changing unbalance;
- `curves/<type>-<period>.../`: the AUTO runs of a curve, `start` and one per
  direction, `forward` and `backward`.
"""

import itertools
import json
import math
import shutil
import warnings
from collections.abc import Sequence
from concurrent.futures import Executor
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt

from autowhirl.auto import Constants, read_branches, run
from autowhirl.models import (
    ECCENTRICITY,
    MODELS,
    PARAMETER_NAMES,
    PERIOD,
    SPEED,
    TORUS_ANGLE,
    UNBALANCE,
)
from autowhirl.study import (
    DEFAULT_SETTINGS,
    Result,
    Study,
    calculate,
    find_hopf_points,
    read_result,
    same_place,
)

# Added to the unbalances of the study: below the lowest period doublings there
# is a curve of torus bifurcations that begins at the Hopf point.
_NEAR_HOPF = 0.01
_SMALLEST_UNBALANCE = 1e-3
# Points closer than this, relative to their size, are on the same curve.
_SAME = 5e-3
# Changes smaller than this are rounding in the files of AUTO.
_SMALLEST_STEP = 1e-5
# Fewer intervals and a larger tolerance than for one parameter give a speed
# within 0.1 % (docs/numerics/accuracy.md).
_INTERVALS = 40
_CURVE = Constants(
    parnames=dict(PARAMETER_NAMES), IPS=2, ISW=2, ILP=0, ISP=0,
    ICP=[SPEED, UNBALANCE, PERIOD], NCOL=4, NMX=800, ITNW=7,
    EPSL=1e-6, EPSU=1e-6, EPSS=1e-4, DS=1e-3, DSMIN=1e-7, DSMAX=0.05,
)  # fmt: skip
# Speed, unbalance and the norm of the solution, which tells apart two curves
# that cross in the plane.
_COORDINATES = ('speed', 'unbalance', 'L2-NORM')


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Curve:
    """The bifurcations of one type in the plane of speed and unbalance.

    Attributes:
        type: type of the bifurcation: `PD`, `TR` or `LP`.
        period: period of the motion that bifurcates, in revolutions.
        speed: speed of each point.
        unbalance: unbalance of each point.
    """

    type: str
    period: int
    speed: npt.NDArray[np.float64]
    unbalance: npt.NDArray[np.float64]


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class StabilityMap:
    """The stored curves of one load.

    Attributes:
        hopf_speeds: speeds of the Hopf points without unbalance.
        motions: the motions for some values of the unbalance.
        curves: the curves of their bifurcations.
    """

    hopf_speeds: list[float]
    motions: list[Result]
    curves: list[Curve]


@dataclass(frozen=True, slots=True, kw_only=True)
class _Start:
    """A bifurcation of a motion, from which a curve can begin."""

    type: str
    period: int
    label: int
    solutions: Path
    place: tuple[float, ...]

    @property
    def kind(self) -> str:
        return f'{self.type}-{self.period}'


def calculate_map(
    study: Study, load: float, directory: Path, pool: Executor
) -> StabilityMap:
    """Calculate the stability map of a load.

    Args:
        study: the model, its parameters and the unbalances to begin with.
        load: dimensionless load.
        directory: result directory; an earlier map in it is replaced.
        pool: runs the calculations in parallel.
    """
    if (directory / 'map.json').is_file():
        shutil.rmtree(directory)
    study = study.updated(
        loads=(load,),
        unbalances=(_NEAR_HOPF, *(a for a in study.unbalances if a > 0)),
        phases=study.phases[:1],
        doublings=1,
    )
    directory.mkdir(parents=True, exist_ok=True)
    _write(directory, study, [])
    cases = study.cases()
    balanced = study.updated(unbalances=(0,)).cases()[0]
    hopf = pool.submit(
        find_hopf_points, study, balanced, directory / 'equilibria'
    )
    motions = list(
        pool.map(
            calculate,
            itertools.repeat(study),
            cases,
            [directory / case.name for case in cases],
        )
    )
    hopf.result()
    starts = [
        start
        for case, motion in zip(cases, motions, strict=True)
        for start in _bifurcations(motion, directory / case.name)
    ]
    starts += _change_unbalance(
        study, motions[-1], directory / cases[-1].name, directory / 'unbalance'
    )
    names: list[str] = []
    numbers = itertools.count(1)
    while starts:
        # One curve of each kind at a time, as it can hold the other points.
        batch = list({start.kind: start for start in starts[::-1]}.values())
        numbered = [f'{start.kind}-no{next(numbers)}' for start in batch]
        curves = pool.map(
            _follow,
            itertools.repeat(study),
            batch,
            [directory / 'curves' / name for name in numbered],
        )
        for name, start, points in zip(numbered, batch, curves, strict=True):
            starts.remove(start)
            if len(points):
                names.append(name)
                starts = [
                    other
                    for other in starts
                    if other.kind != start.kind
                    or _distances(other.place, points).min() > _SAME
                ]
    _write(directory, study, names)
    return read_map(directory)


def _write(directory: Path, study: Study, curves: list[str]) -> None:
    content = {
        'study': study.model_dump(),
        'motions': [case.name for case in study.cases()],
        'curves': curves,
    }
    (directory / 'map.json').write_text(
        json.dumps(content, indent=2) + '\n', encoding='utf-8'
    )


def read_map(directory: Path) -> StabilityMap:
    """Read a stored stability map."""
    stored = json.loads((directory / 'map.json').read_text('utf-8'))
    (equilibria,) = read_result(directory / 'equilibria').runs
    curves = []
    for name in stored['curves']:
        kind, period, _ = name.split('-')
        points = _read_curve(directory / 'curves' / name)
        curves.append(
            Curve(
                type=kind,
                period=int(period),
                speed=points[:, 0],
                unbalance=points[:, 1],
            )
        )
    return StabilityMap(
        hopf_speeds=[p.values['speed'] for p in equilibria.points('HB')],
        motions=[read_result(directory / name) for name in stored['motions']],
        curves=curves,
    )


def _bifurcations(motion: Result, directory: Path) -> list[_Start]:
    """Return the bifurcations of the motions of period 1 and 2.

    A branch of period 2 begins and ends at a period doubling. AUTO can report
    a fold there, but it is none in the plane of speed and unbalance.
    """
    doublings = [p for r in motion.runs for p in r.points('PD')]
    return [
        _Start(
            type=point.type,
            period=1 if run.name.startswith('rotation') else 2,
            label=point.label,
            solutions=directory / run.name / 'fort.8',
            place=(
                point.values['speed'],
                motion.case.unbalance,
                point.values['L2-NORM'],
            ),
        )
        for run in motion.runs
        for point in run.points('PD', 'TR', 'LP')
        if point.type != 'LP'
        or not any(same_place(point, other) for other in doublings)
    ]


def _change_unbalance(
    study: Study, motion: Result, directory: Path, workdir: Path
) -> list[_Start]:
    """Return the bifurcations at the last speed of a motion of period 1.

    The motion is followed from its own unbalance, the largest one of the study,
    to a small one.
    """
    rotation = motion.runs[0]
    result = run(
        MODELS[study.model].executable(contact=study.contact is not None),
        DEFAULT_SETTINGS.constants(MODELS[study.model]).updated(
            ICP=[UNBALANCE, PERIOD, ECCENTRICITY],
            IRS=rotation.branch.special_points()[-1].label,
            DS=-1e-3,
            UZSTOP={
                UNBALANCE: (_SMALLEST_UNBALANCE, motion.case.unbalance),
                ECCENTRICITY: study.stop_eccentricity,
            },
        ),
        workdir,
        start=directory / rotation.name / 'fort.8',
    )
    return [
        _Start(
            type=point.type,
            period=1,
            label=point.label,
            solutions=result.solutions_file,
            place=(
                float(rotation.branch['speed'][-1]),
                point.values['unbalance'],
                point.values['L2-NORM'],
            ),
        )
        for point in result.branches[0].special_points()
        if point.type in {'PD', 'TR', 'LP'}
    ]


def _follow(
    study: Study, start: _Start, directory: Path
) -> npt.NDArray[np.float64]:
    """Follow the curve through a bifurcation in both directions.

    Returns no points if AUTO cannot leave the start, which happens where the
    orbit passes a state without pure squeeze velocity
    (docs/numerics/accuracy.md#stability-maps).
    """
    model = MODELS[study.model]
    executable = model.executable(contact=study.contact is not None)
    constants = _CURVE.updated(
        NDIM=model.states + 2, NTST=_INTERVALS * start.period
    )
    if start.type == 'LP':
        # Fold curves can cross states without pure squeeze velocity. Large
        # steps pass them.
        constants = constants.updated(DSMAX=0.1)
    # AUTO first extends the solution, and only then follows the curve.
    with warnings.catch_warnings(action='ignore'):
        first = run(
            executable,
            constants.updated(IRS=start.label),
            directory / 'start',
            start=start.solutions,
        )
    end = first.branches[0].special_points()[-1]
    if end.type != 'EP':
        return np.empty((0, len(_COORDINATES)))
    limits = {
        # A curve can begin at the last speed, where AUTO would not stop.
        SPEED: (study.first_speed, 1.0001 * study.last_speed),
        UNBALANCE: (_SMALLEST_UNBALANCE, max(study.unbalances)),
        ECCENTRICITY: study.stop_eccentricity,
    }
    if start.type == 'TR':
        # Here the curve ends on one of folds or period doublings. AUTO would
        # follow it back.
        limits[TORUS_ANGLE] = (0.0, math.pi)
    stuck = []
    for name, step in (('forward', 1e-3), ('backward', -1e-3)):
        with warnings.catch_warnings(action='ignore'):
            result = run(
                executable,
                constants.updated(IRS=end.label, DS=step, UZSTOP=limits),
                directory / name,
                start=first.solutions_file,
            )
        points = _one_way(directory / name)
        stuck.append(
            result.branches[0].special_points()[-1].type == 'MX'
            and len(points) == len(result.branches[0])
        )
        if _closing_line(points):
            break
    points = _read_curve(directory)
    if all(stuck) and (np.ptp(points, axis=0) < _SAME * points[0]).all():
        return np.empty((0, len(_COORDINATES)))
    if any(stuck):
        warnings.warn(f'{directory}: this curve is incomplete', stacklevel=2)
    return points


def _points(workdir: Path) -> npt.NDArray[np.float64]:
    (branch,) = read_branches(workdir / 'fort.7')
    return np.column_stack([branch[name] for name in _COORDINATES])


def _read_curve(directory: Path) -> npt.NDArray[np.float64]:
    """Return the points of a curve in order, one row per point."""
    forward = _one_way(directory / 'forward')
    if closing := _closing_line(forward):
        return np.concatenate((forward[: closing + 1], forward[:1]))
    return np.concatenate((_one_way(directory / 'backward')[:0:-1], forward))


def _one_way(workdir: Path) -> npt.NDArray[np.float64]:
    """Return the points of a run up to the end of the curve.

    A fold curve of period 2 ends where the motion becomes that of period 1.
    AUTO follows it back from there, with the motion shifted by a revolution. A
    curve also ends without unbalance, a limit that AUTO can step over.
    """
    points = _points(workdir)
    below = np.flatnonzero(points[:, 1] < 0.99 * _SMALLEST_UNBALANCE)
    if len(below):
        points = points[: below[0]]
    # On a sharp bend the norm of the solution goes on in the same direction.
    step = np.diff(points / points.max(axis=0), axis=0)
    length = np.linalg.norm(step, axis=1)
    turns = np.flatnonzero(
        ((step[1:] * step[:-1]).sum(axis=1) < -0.99 * length[1:] * length[:-1])
        & (np.minimum(length[1:], length[:-1]) > _SMALLEST_STEP)
    )
    return points[: turns[0] + 2] if len(turns) else points


def _distances(
    place: Sequence[float] | npt.NDArray[np.float64],
    points: npt.NDArray[np.float64],
) -> npt.NDArray[np.float64]:
    """Return the relative distance of a place to each line between points."""
    scaled = points / np.maximum(np.abs(place), 0.1)
    target = np.asarray(place) / np.maximum(np.abs(place), 0.1)
    step = np.diff(scaled, axis=0)
    offset = target - scaled[:-1]
    length = np.maximum((step**2).sum(axis=1), 1e-30)
    along = np.clip((step * offset).sum(axis=1) / length, 0, 1)
    return np.linalg.norm(offset - along[:, None] * step, axis=1)


def _closing_line(points: npt.NDArray[np.float64]) -> int | None:
    """Return the line between points where a curve is back at its beginning.

    A closed curve returns in the direction in which it began. A narrow wedge
    passes its beginning in the opposite direction, and goes on.
    """
    step = np.diff(points / np.maximum(np.abs(points[0]), 0.1), axis=0)
    near = _distances(points[0], points) < _SAME
    left = np.flatnonzero(~near)
    if not len(left):
        return None
    back = np.flatnonzero(near[left[0] :] & (step[left[0] :] @ step[0] > 0))
    return int(left[0] + back[0]) if len(back) else None
