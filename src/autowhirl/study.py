"""Studies: which cases to calculate, and the recipes to calculate them.

A study file (TOML) names the model and the parameter values. Each combination
of load and unbalance is a case, with its own result directory:

- `result.json`: the study, the case and the versions of the programs;
- one directory per AUTO run, with AUTO's files (see `autowhirl.auto.runner`);
- `plots/`: the plots.
"""

import hashlib
import itertools
import json
import logging
import shutil
import subprocess
import tomllib
import warnings
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Self

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, field_validator

from autowhirl.auto import (
    Constants,
    find_executable,
    read_branches,
    read_solutions,
    read_spectra,
    run,
)
from autowhirl.branch import Branch, Solution, SpecialPoint, Spectrum
from autowhirl.models import (
    CLEARANCE,
    CONTACT_COEFFICIENT,
    ECCENTRICITY,
    FRICTION,
    KAPPA,
    LOAD,
    MODELS,
    PARAMETER_NAMES,
    PERIOD,
    SPEED,
    UNBALANCE,
)
from autowhirl.start import equilibrium, resting_orbit

type Positive = Annotated[float, Field(gt=0, allow_inf_nan=False)]
type NonNegative = Annotated[float, Field(ge=0, allow_inf_nan=False)]

_LOG = logging.getLogger(__name__)

_COMMON = Constants(
    parnames=dict(PARAMETER_NAMES), NMX=6000, ILP=1, ISP=2,
    ITNW=7, DSMIN=1e-7, DS=1e-3,
)  # fmt: skip
_EQUILIBRIA = _COMMON.updated(
    NDIM=4, IPS=1, ICP=[SPEED, ECCENTRICITY], DSMAX=0.02,
    EPSL=1e-10, EPSU=1e-10, EPSS=1e-8,
)  # fmt: skip
# Changes for the branches of doubled period: the factors for the number of
# intervals and for the largest step, and whether to locate folds (ILP). AUTO
# must find the point where such a branch returns to the one it came from, but
# this is a fold as well. If AUTO locates the fold first, it can set the test
# value of the branch point to zero there, sees no change of sign in the next
# step either, and goes round again (`Run.goes_round`).
_DOUBLED = ((2, 0.4, 1), (4, 0.2, 0), (4, 0.2, 0))
# Multipliers closer to the unit circle are not counted as stable or unstable:
# near a flat fold their error reaches 2e-3.
_ON_CIRCLE = 1e-2
# AUTO can report a flat fold more than once within this number of points.
_SAME_FOLD = 10
# How often a run is repeated with half the step if AUTO missed a point.
_REPEATS = 3


@dataclass(frozen=True, slots=True, kw_only=True)
class Settings:
    """Numerical settings for periodic orbits, chosen with `mise run accuracy`.

    Attributes:
        intervals: mesh intervals per revolution of the rotor.
        tolerance: relative tolerance of the parameters and the solution.
        largest_step: largest step along the branch.
    """

    intervals: int = 80
    tolerance: float = 1e-7
    largest_step: float = 0.05

    def constants(self) -> Constants:
        """Return the AUTO constants."""
        return _COMMON.updated(
            NDIM=6,
            IPS=2,
            ICP=[SPEED, PERIOD, ECCENTRICITY],
            NTST=self.intervals,
            NCOL=4,
            DSMAX=self.largest_step,
            EPSL=self.tolerance,
            EPSU=self.tolerance,
            EPSS=100 * self.tolerance,
        )

    def doubled(self, level: int) -> Constants:
        """Return the constants for a branch after some period doublings."""
        intervals, step, folds = _DOUBLED[level - 1]
        return self.constants().updated(
            NTST=intervals * self.intervals,
            DSMAX=step * self.largest_step,
            ILP=folds,
        )


DEFAULT_SETTINGS = Settings()


class Contact(BaseModel):
    """The optional table `[contact]` of a study file: asperity contact.

    The default values are those of the theory page (eq:contact-force).

    Attributes:
        coefficient: contact coefficient.
        clearance: clearance divided by the roughness.
        friction: Coulomb friction coefficient.
        largest_eccentricity: eccentricity ratio at which a calculation with
            contact stops, instead of that of the study.
    """

    model_config = ConfigDict(extra='forbid', frozen=True)

    coefficient: Positive = 30.0
    clearance: Positive = 50.0
    friction: NonNegative = 0.0
    largest_eccentricity: Annotated[float, Field(gt=0, lt=1)] = 0.999


class Case(BaseModel):
    """One combination of parameter values."""

    model_config = ConfigDict(extra='forbid', frozen=True)

    load: Positive
    unbalance: NonNegative
    kappa: Positive
    contact: Contact | None = None

    @property
    def name(self) -> str:
        """Name of the result directory."""
        name = (
            f'load={self.load:g}_unbalance={self.unbalance:g}'
            f'_kappa={self.kappa:g}'
        )
        if self.contact and self.contact.friction:
            name += f'_friction={self.contact.friction:g}'
        return name

    def parameters(self, *, speed: float, unbalance: float) -> dict[int, float]:
        """Return AUTO's parameters at a point where a calculation starts."""
        values = {
            SPEED: speed,
            LOAD: self.load,
            UNBALANCE: unbalance,
            KAPPA: self.kappa,
        }
        if self.contact:
            values |= {
                CONTACT_COEFFICIENT: self.contact.coefficient,
                CLEARANCE: self.contact.clearance,
                FRICTION: self.contact.friction,
            }
        return values


class Plots(BaseModel):
    """The optional table `[plots]` of a study file.

    Attributes:
        speeds: speed range of the bifurcation diagram; without it the range
            includes all bifurcations.
        overview_speeds: speed range of all diagrams in the overview.
    """

    model_config = ConfigDict(extra='forbid', frozen=True)

    speeds: tuple[NonNegative, Positive] | None = None
    overview_speeds: tuple[NonNegative, Positive] = (0, 10)


class Study(BaseModel):
    """The content of a study file.

    Attributes:
        model: name of the model, a key of `autowhirl.models.MODELS`.
        kappa: slenderness of the bearings.
        loads: dimensionless loads.
        unbalances: dimensionless unbalances.
        first_speed: speed at which every calculation starts.
        last_speed: speed at which it stops.
        largest_eccentricity: eccentricity ratio at which it stops. Closer to
            the wall the bearing models are not valid.
        doublings: how many period doublings to follow one after another.
        contact: asperity contact; without it the surfaces never touch.
        plots: settings of the plots.
    """

    model_config = ConfigDict(extra='forbid', frozen=True)

    model: str
    kappa: Positive
    loads: Annotated[tuple[Positive, ...], Field(min_length=1)]
    unbalances: Annotated[tuple[NonNegative, ...], Field(min_length=1)]
    first_speed: Positive
    last_speed: Positive
    largest_eccentricity: Annotated[float, Field(gt=0, lt=1)]
    doublings: Annotated[int, Field(ge=0, le=len(_DOUBLED))]
    contact: Contact | None = None
    plots: Plots = Plots()

    @field_validator('model')
    @classmethod
    def _known_model(cls, name: str) -> str:
        if name not in MODELS:
            raise ValueError(f'unknown model; choose from {sorted(MODELS)}')
        return name

    @classmethod
    def read(cls, path: Path) -> Self:
        """Read a study file."""
        return cls.model_validate(tomllib.loads(path.read_text('utf-8')))

    def updated(self, **changes: object) -> Self:
        """Return a validated copy with some values changed."""
        return self.model_validate(self.model_dump() | changes)

    @property
    def stop_eccentricity(self) -> float:
        """Eccentricity ratio at which a calculation stops."""
        return (self.contact or self).largest_eccentricity

    def cases(self) -> list[Case]:
        """Return all combinations of load and unbalance."""
        return [
            Case(
                load=load,
                unbalance=unbalance,
                kappa=self.kappa,
                contact=self.contact,
            )
            for load in self.loads
            for unbalance in self.unbalances
        ]


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Run:
    """One stored AUTO run, which computed one branch.

    Attributes:
        name: name of its directory, such as `rotation` or `period-2`.
        branch: the branch.
        solutions: the labelled solutions of the branch.
        spectra: eigenvalues or Floquet multipliers per point.
    """

    name: str
    branch: Branch
    solutions: list[Solution]
    spectra: list[Spectrum]

    def points(self, *types: str) -> list[SpecialPoint]:
        """Return the special points of these types."""
        return [p for p in self.branch.special_points() if p.type in types]

    def spectrum(self, point: SpecialPoint) -> Spectrum:
        """Return the eigenvalues or multipliers at a point."""
        return next(s for s in self.spectra if s.index == point.index)

    def solution(self, point: SpecialPoint) -> Solution:
        """Return the solution at a point."""
        return next(s for s in self.solutions if s.label == point.label)

    def misses_bifurcation(self) -> bool:
        """Tell whether AUTO missed a bifurcation of periodic orbits.

        AUTO looks for a sign change of the distance to the unit circle of the
        multiplier closest to it. If two multipliers meet on the negative real
        axis and one of them leaves the circle within the same step, the other
        one can be the closest, and AUTO reports nothing. The number of stable
        multipliers then changes without a special point.
        """
        special = {p.index for p in self.points('PD', 'TR', 'LP', 'BP')}
        before = None
        for spectrum in self.spectra:
            distances = np.sort(np.abs(np.abs(spectrum.values) - 1))
            if spectrum.index in special:
                before = None
            elif distances[1] > _ON_CIRCLE:  # distances[0]: always 0 (phase)
                if before not in {None, spectrum.stable}:
                    return True
                before = spectrum.stable
        return False

    def goes_round(self) -> bool:
        """Tell whether the branch passes a bifurcation for the second time.

        AUTO then missed the point where a branch of doubled period ends.
        """
        points = self.points('PD', 'TR', 'LP')
        return any(
            a.type == b.type
            and same_place(a, b)
            and b.index - a.index > _SAME_FOLD
            for a, b in itertools.combinations(points, 2)
        )


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Result:
    """The stored runs of a case, in the order in which they were made."""

    study: Study
    case: Case
    runs: list[Run]

    @property
    def branches(self) -> list[Branch]:
        """The branches of all runs."""
        return [run.branch for run in self.runs]


def read_result(directory: Path) -> Result:
    """Read a result directory; an incomplete one gives the runs it has."""
    stored = json.loads((directory / 'result.json').read_text('utf-8'))
    return Result(
        study=Study.model_validate(stored['study']),
        case=Case.model_validate(stored['case']),
        runs=[_read_run(directory / name) for name in stored['runs']],
    )


def _read_run(workdir: Path) -> Run:
    (branch,) = read_branches(workdir / 'fort.7')
    (spectra,) = read_spectra(workdir / 'fort.9')
    return Run(
        name=workdir.name,
        branch=branch,
        solutions=read_solutions(workdir / 'fort.8'),
        spectra=spectra,
    )


class _Recorder:
    """Runs AUTO in the result directory of a case and records each run."""

    def __init__(self, study: Study, case: Case, directory: Path) -> None:
        self.study = study
        self.case = case
        self.directory = directory
        model, contact = MODELS[study.model], case.contact is not None
        self.model = model.executable(contact=contact)
        self.balanced = model.executable(contact=contact, balanced=True)
        self.names: list[str] = []
        if (directory / 'result.json').is_file():
            shutil.rmtree(directory)
        directory.mkdir(parents=True, exist_ok=True)
        self._write()

    def run(
        self,
        name: str,
        constants: Constants,
        *,
        balanced: bool = False,
        start: Run | None = None,
    ) -> Run:
        """Follow a branch from the start point given in the constants.

        If AUTO missed a point, the run is repeated with smaller steps. The
        progress is logged.
        """
        model = self.balanced if balanced else self.model
        workdir = self.directory / name
        values = constants.values()
        solutions = self.directory / start.name / 'fort.8' if start else None
        for halvings in range(_REPEATS + 1):
            shutil.rmtree(workdir, ignore_errors=True)  # the previous attempt
            again = ', again with half the step: AUTO missed a point'
            _LOG.info('\n%s%s', name, again if halvings else '')
            log = _progress_logger()
            run(
                model,
                constants.updated(
                    DSMAX=values['DSMAX'] / 2**halvings,
                    NMX=values['NMX'] * 2**halvings,
                ),
                workdir,
                start=solutions,
                watch=log,
            )
            result = _read_run(workdir)
            log(result.branch)
            if not result.branch.periodic or not (
                result.misses_bifurcation() or result.goes_round()
            ):
                break
        else:
            warnings.warn(
                f'{workdir}: AUTO missed a bifurcation, also with small steps',
                stacklevel=2,
            )
        if result.branch.special_points()[-1].type == 'EP':
            warnings.warn(f'{workdir}: AUTO used all its steps', stacklevel=2)
        self.names.append(name)
        self._write()
        return result

    def rest(self) -> tuple[float, float]:
        """Return the equilibrium of the balanced rotor at the first speed."""
        speed = self.study.first_speed
        parameters = self.case.parameters(speed=speed, unbalance=0)
        return equilibrium(self.balanced, list(parameters.values()))

    def _write(self) -> None:
        content = {
            'study': self.study.model_dump(),
            'case': self.case.model_dump(),
            'runs': self.names,
            'git_revision': _git_revision(),
            'executables': {
                name: hashlib.sha256(
                    find_executable(name).read_bytes()
                ).hexdigest()
                for name in (self.model, self.balanced)
            },
        }
        (self.directory / 'result.json').write_text(
            json.dumps(content, indent=2) + '\n', encoding='utf-8'
        )


def _progress_logger() -> Callable[[Branch], None]:
    """Return a function that logs what is new on a growing branch.

    These are the special points and, to show how far AUTO is, the last point.
    """
    known = 0

    def log(branch: Branch) -> None:
        nonlocal known
        labelled = {p.index: p.type for p in branch.special_points()}
        last = len(branch) - 1
        for i in range(known, len(branch)):
            if i in labelled or i == last:
                stable = branch.stable is not None and branch.stable[i]
                _LOG.info(
                    '  point %4d  speed %8.5f  eccentricity %.5f  %s',
                    i + 1,
                    branch['speed'][i],
                    branch['eccentricity'][i],
                    labelled.get(i) or ('stable' if stable else 'unstable'),
                )
        known = len(branch)

    return log


def _git_revision() -> str | None:
    """Return the commit of the source, with a mark for local changes."""
    result = subprocess.run(
        ['git', 'describe', '--always', '--dirty', '--abbrev=40'],
        cwd=Path(__file__).parent,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() or None


def find_hopf_points(study: Study, case: Case, directory: Path) -> Result:
    """Follow the equilibria of the balanced rotor with increasing speed."""
    recorder = _Recorder(study, case, directory)
    _follow_equilibria(recorder)
    return read_result(directory)


def calculate(
    study: Study,
    case: Case,
    directory: Path,
    *,
    settings: Settings = DEFAULT_SETTINGS,
) -> Result:
    """Calculate the branches of a case.

    Without unbalance these are the equilibria and the whirl that begins at
    their Hopf point, and otherwise the motion with the period of the rotation
    and the branches of doubled period.
    """
    recorder = _Recorder(study, case, directory)
    if case.unbalance == 0:
        equilibria = _follow_equilibria(recorder)
        _follow_whirl(recorder, equilibria, settings)
    else:
        rotation = _follow_rotation(recorder, settings)
        _follow_doublings(recorder, rotation, settings)
    return read_result(directory)


def _follow_equilibria(recorder: _Recorder) -> Run:
    study, case = recorder.study, recorder.case
    x, y = recorder.rest()
    return recorder.run(
        'equilibria',
        _EQUILIBRIA.updated(
            U={1: x, 2: 0.0, 3: y, 4: 0.0},
            PAR=case.parameters(speed=study.first_speed, unbalance=0),
            UZSTOP={SPEED: study.last_speed},
        ),
        balanced=True,
    )


def _limits(study: Study) -> dict[int, float]:
    return {SPEED: study.last_speed, ECCENTRICITY: study.stop_eccentricity}


def _follow_whirl(
    recorder: _Recorder, equilibria: Run, settings: Settings
) -> None:
    for i, hopf in enumerate(equilibria.points('HB')):
        recorder.run(
            _numbered('whirl', i),
            settings.constants().updated(
                NDIM=4, IRS=hopf.label, UZSTOP=_limits(recorder.study)
            ),
            balanced=True,
            start=equilibria,
        )


def _follow_rotation(recorder: _Recorder, settings: Settings) -> Run:
    """Follow the motion of the unbalanced rotor.

    The start is the balanced rotor at rest, for which the solution is known
    exactly. Its unbalance is increased first, and then the speed.
    """
    study, case = recorder.study, recorder.case
    orbits = settings.constants()
    workdir = recorder.directory / 'unbalance'
    run(
        recorder.model,
        orbits.updated(
            ICP=[UNBALANCE, PERIOD, ECCENTRICITY],
            PAR=case.parameters(speed=study.first_speed, unbalance=0),
            ILP=0,
            DS=0.01,
            DSMAX=0.1,
            UZSTOP={UNBALANCE: case.unbalance},
        ),
        workdir,
        start=resting_orbit(
            recorder.rest(), study.first_speed, settings.intervals * 4
        ),
    )
    unbalanced = _read_run(workdir)
    return recorder.run(
        'rotation',
        orbits.updated(
            IRS=unbalanced.branch.special_points()[-1].label,
            PAR={UNBALANCE: case.unbalance},  # AUTO stops within its tolerance
            UZSTOP=_limits(study),
        ),
        start=unbalanced,
    )


def _follow_doublings(
    recorder: _Recorder, rotation: Run, settings: Settings
) -> None:
    """Follow the branches of doubled period, level by level."""
    parents = [rotation]
    for level in range(1, recorder.study.doublings + 1):
        children: list[Run] = []
        for parent, point in _branching_points(parents, children):
            children.append(
                recorder.run(
                    _numbered(f'period-{2**level}', len(children)),
                    settings.doubled(level).updated(
                        IRS=point.label,
                        ISW=-1,
                        STOP=['BP1'],
                        UZSTOP=_limits(recorder.study),
                    ),
                    start=parent,
                )
            )
        parents = children


def _branching_points(
    parents: list[Run], children: list[Run]
) -> Iterator[tuple[Run, SpecialPoint]]:
    """Yield the period doublings where no child ends yet.

    A doubled branch usually connects two period doublings of its parent.
    `children` grows while this iterates.
    """
    for parent in parents:
        for point in parent.points('PD'):
            ends = [p for child in children for p in child.points('BP')]
            if not any(same_place(point, end) for end in ends):
                yield parent, point


def same_place(a: SpecialPoint, b: SpecialPoint) -> bool:
    """Tell whether two special points are the same one, on two branches."""
    return all(
        abs(a.values[name] - b.values[name]) < 1e-3 * abs(a.values[name])
        for name in ('speed', 'eccentricity')
    )


def _numbered(name: str, index: int) -> str:
    return name if index == 0 else f'{name}-no{index + 1}'
