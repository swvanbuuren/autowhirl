"""Studies: which cases to calculate, and the recipes to calculate them.

A study file (TOML) names the model and the parameter values. Each combination
of load and unbalance is a case, with its own result directory:

- `result.json`: the study, the case and the versions of the programs;
- one directory per AUTO run, with AUTO's files (see `autowhirl.auto.runner`);
- `motions.npz`: the motions between them, if they were integrated in time (see
  `autowhirl.integration`);
- `plots/`: the plots.
"""

import dataclasses
import hashlib
import itertools
import json
import logging
import math
import operator
import shutil
import subprocess
import tomllib
import warnings
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Self

import numpy as np
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from autowhirl.auto import (
    Constants,
    find_executable,
    read_branches,
    read_solutions,
    read_spectra,
    run,
)
from autowhirl.branch import (
    Branch,
    Solution,
    SpecialPoint,
    Spectrum,
    type_name,
)
from autowhirl.integration import (
    Gap,
    IntegrationSettings,
    Motions,
    System,
    fill_gaps,
)
from autowhirl.models import (
    CLEARANCE,
    CONICAL_SHARE,
    CONTACT_COEFFICIENT,
    ECCENTRICITY,
    FRICTION,
    INERTIA_RATIO,
    KAPPA,
    LOAD,
    MODELS,
    PARAMETER_NAMES,
    PERIOD,
    PHASE,
    SPAN,
    SPEED,
    TILT_RESPONSE,
    UNBALANCE,
    Model,
    parameter_list,
)
from autowhirl.modes import hopf_share, mode_name
from autowhirl.start import equilibrium, resting_orbit

type Positive = Annotated[float, Field(gt=0, allow_inf_nan=False)]
type NonNegative = Annotated[float, Field(ge=0, allow_inf_nan=False)]
type Phase = Annotated[float, Field(ge=0, le=180)]

_LOG = logging.getLogger(__name__)

_COMMON = Constants(
    parnames=dict(PARAMETER_NAMES), NMX=6000, ILP=1, ISP=2,
    ITNW=7, DSMIN=1e-7, DS=1e-3,
)  # fmt: skip
_EQUILIBRIA = _COMMON.updated(
    IPS=1, DSMAX=0.02,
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
_TORUS = 8  # AUTO's code of a torus bifurcation
# AUTO can report a flat fold more than once within this number of points.
_SAME_FOLD = 10
# Largest difference between the eccentricity ratios of two equal paths.
_EQUAL_PATHS = 1e-3
# How often a run is repeated with a smaller step if AUTO missed a point, and
# the factor. It is irrational, because half the step meets the same points of
# the branch again, and so can miss the same bifurcation. The part of the branch
# in which AUTO notices it can be as short as 0.001 in speed.
_REPEATS = 6
_SMALLER = (math.sqrt(5) - 1) / 2
# Ranges of speed without stable motion that are shorter than this lie between
# points that belong together, such as a period doubling and the first point of
# the doubled branch.
_SMALLEST_GAP = 0.01
_MOTIONS = 'motions.npz'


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

    def constants(self, model: Model) -> Constants:
        """Return the AUTO constants for a rotor with unbalance."""
        return _COMMON.updated(
            NDIM=model.states + 2,
            IPS=2,
            ICP=[SPEED, PERIOD, ECCENTRICITY, *model.measures],
            NTST=self.intervals,
            NCOL=4,
            DSMAX=self.largest_step,
            EPSL=self.tolerance,
            EPSU=self.tolerance,
            EPSS=100 * self.tolerance,
        )

    def doubled(self, model: Model, level: int) -> Constants:
        """Return the constants for a branch after some period doublings."""
        intervals, step, folds = _DOUBLED[level - 1]
        return self.constants(model).updated(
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


class Rotor(BaseModel):
    """The table `[rotor]` of a study file: the proportions of the rotor.

    The rotor is a cylinder of uniform density (eq:misaligned-rotor-cylinder).

    Attributes:
        span: distance between the bearings, divided by their length.
        length: length of the rotor, divided by that of the bearings.
    """

    model_config = ConfigDict(extra='forbid', frozen=True)

    span: Positive
    length: Positive

    def parameters(self, kappa: float) -> dict[int, float]:
        """Return the parameters of the conical motion."""
        inertia = 3 * kappa**2 + self.length**2
        return {
            TILT_RESPONSE: 3 * self.span**2 / inertia,
            INERTIA_RATIO: 6 * kappa**2 / inertia,
        }


class Case(BaseModel):
    """One combination of parameter values."""

    model_config = ConfigDict(extra='forbid', frozen=True)

    load: Positive
    unbalance: NonNegative
    kappa: Positive
    phase: Phase = 0
    rotor: Rotor | None = None
    contact: Contact | None = None
    tilted_film: bool = False

    @property
    def name(self) -> str:
        """Name of the result directory."""
        name = f'load={self.load:g}_unbalance={self.unbalance:g}'
        if self.rotor and self.unbalance:
            name += f'_phase={self.phase:g}'
        name += f'_kappa={self.kappa:g}'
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
        if self.rotor:
            # The numbers of the parameters stay the same without contact.
            for unused in (CONTACT_COEFFICIENT, CLEARANCE, FRICTION):
                values.setdefault(unused, 0.0)
            values[PHASE] = math.radians(self.phase)
            values |= self.rotor.parameters(self.kappa)
            if self.tilted_film:
                values[SPAN] = self.rotor.span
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
    overview_speeds: tuple[NonNegative, Positive] = (0, 20)


class Study(BaseModel):
    """The content of a study file.

    Attributes:
        model: name of the model, a key of `autowhirl.models.MODELS`.
        kappa: slenderness of the bearings.
        loads: dimensionless loads.
        unbalances: dimensionless unbalances.
        phases: angles between the unbalances at both bearings in degrees, only
            for a rotor that tilts.
        rotor: proportions of the rotor, only for a rotor that tilts.
        first_speed: speed at which every calculation starts.
        last_speed: speed at which it stops.
        largest_eccentricity: eccentricity ratio at which it stops. Closer to
            the wall the bearing models are not valid.
        doublings: how many period doublings to follow one after another.
        contact: asperity contact; without it the surfaces never touch.
        tilted_film: whether the lubricant film includes the tilt of the
            journals within their bearings.
        plots: settings of the plots.
    """

    model_config = ConfigDict(extra='forbid', frozen=True)

    model: str
    kappa: Positive
    loads: Annotated[tuple[Positive, ...], Field(min_length=1)]
    unbalances: Annotated[tuple[NonNegative, ...], Field(min_length=1)]
    phases: Annotated[tuple[Phase, ...], Field(min_length=1)] = (0,)
    rotor: Rotor | None = None
    first_speed: Positive
    last_speed: Positive
    largest_eccentricity: Annotated[float, Field(gt=0, lt=1)]
    doublings: Annotated[int, Field(ge=0, le=len(_DOUBLED))]
    contact: Contact | None = None
    tilted_film: bool = False
    plots: Plots = Plots()

    @field_validator('model')
    @classmethod
    def _known_model(cls, name: str) -> str:
        if name not in MODELS:
            raise ValueError(f'unknown model; choose from {sorted(MODELS)}')
        return name

    @model_validator(mode='after')
    def _tilt_belongs_to_model(self) -> Self:
        if MODELS[self.model].journals == 1:
            if self.rotor or self.phases != (0,):
                raise ValueError(f'{self.model} has no phases and no [rotor]')
        elif not self.rotor:
            raise ValueError(f'{self.model} needs the table [rotor]')
        return self

    @model_validator(mode='after')
    def _model_has_tilted_film(self) -> Self:
        if self.tilted_film and not MODELS[self.model].tilted_film:
            raise ValueError(f'{self.model} has no tilted film')
        return self

    @classmethod
    def read(cls, path: Path) -> Self:
        """Read a study file."""
        return cls.model_validate(tomllib.loads(path.read_text('utf-8')))

    def updated(self, **changes: object) -> Self:
        """Return a validated copy with some values changed."""
        return self.model_validate(self.model_dump() | changes)

    def executable(self, *, balanced: bool = False) -> str:
        """Return the name of the AUTO executable, with or without unbalance."""
        return MODELS[self.model].executable(
            tilted=self.tilted_film,
            contact=self.contact is not None,
            balanced=balanced,
        )

    @property
    def stop_eccentricity(self) -> float:
        """Eccentricity ratio at which a calculation stops."""
        return min(
            (self.contact or self).largest_eccentricity,
            MODELS[self.model].largest_eccentricity,
        )

    def cases(self) -> list[Case]:
        """Return all combinations of load, unbalance and phase.

        Without unbalance there is no phase, and so only one case.
        """
        return [
            Case(
                load=load,
                unbalance=unbalance,
                kappa=self.kappa,
                phase=phase,
                rotor=self.rotor,
                contact=self.contact,
                tilted_film=self.tilted_film,
            )
            for load in self.loads
            for unbalance in self.unbalances
            for phase in (self.phases if unbalance else (0,))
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

    def stable_ends(self) -> list[tuple[float, float, Solution, Solution]]:
        """Return the stable parts of the branch.

        Each has its lowest and highest speed, and the solutions stored closest
        to them. A step has the stability of the point where it ends.
        """
        speeds = self.branch['speed']
        stable = self.branch.stable
        if stable is None:
            return []
        points = self.branch.special_points()

        def closest(index: int) -> Solution:
            point = min(points, key=lambda p: abs(p.index - index))
            return self.solution(point)

        parts = []
        edges = np.flatnonzero(np.diff([False, *stable[1:], False]))
        for first, last in edges.reshape(-1, 2).tolist():
            part = speeds[first : last + 1]
            low, high = int(np.argmin(part)), int(np.argmax(part))
            parts.append(
                (
                    float(part[low]),
                    float(part[high]),
                    closest(first + low),
                    closest(first + high),
                )
            )
        return parts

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

    def turns_back(self) -> bool:
        """Tell whether AUTO went back on its own branch at a branch point.

        The speed changes direction only at a fold otherwise.
        """
        steps = np.diff(self.branch['speed'])
        return any(
            steps[p.index - 1] * steps[p.index] < 0
            for p in self.points('BP')
            if p.index < len(steps)
        )


@dataclass(frozen=True, slots=True, kw_only=True, eq=False)
class Result:
    """The stored runs of a case, in the order in which they were made."""

    study: Study
    case: Case
    runs: list[Run]
    motions: Motions | None = None

    @property
    def branches(self) -> list[Branch]:
        """The branches of all runs."""
        return [run.branch for run in self.runs]

    def gaps(self) -> list[Gap]:
        """Return the ranges of speed in which no calculated motion is stable.

        A stable branch that ends at the largest eccentricity ratio goes on
        above it, so what follows is no gap. All other branches of a balanced
        rotor go on to the last speed.
        """
        parts = sorted(
            (part for run in self.runs for part in run.stable_ends()),
            key=operator.itemgetter(0),
        )
        if not parts:
            return []
        gaps = []
        _, reached, _, below = parts[0]
        for low, high, above, end in parts[1:]:
            gaps.append(Gap(first=reached, last=low, below=below, above=above))
            if high > reached:
                reached, below = high, end
        gaps.append(
            Gap(
                first=reached,
                last=self.study.last_speed,
                below=below,
                above=None,
            )
        )
        return [
            gap
            for gap in gaps
            if gap.last - gap.first > _SMALLEST_GAP and gap.below.type != 'UZ'
        ]

    def hopf_mode(self, point: SpecialPoint) -> str:
        """Return the mode of a Hopf point of a rotor that tilts."""
        solution = self.runs[0].solution(point)
        count = max(self.case.parameters(speed=1, unbalance=0))
        return mode_name(
            hopf_share(
                self.study.executable(balanced=True),
                solution.states[0],
                solution.parameters[:count],
            )
        )


def read_result(directory: Path) -> Result:
    """Read a result directory; an incomplete one gives the runs it has."""
    stored = json.loads((directory / 'result.json').read_text('utf-8'))
    return Result(
        study=Study.model_validate(stored['study']),
        case=Case.model_validate(stored['case']),
        runs=[_read_run(directory / name) for name in stored['runs']],
        motions=Motions.read(directory / _MOTIONS)
        if (directory / _MOTIONS).is_file()
        else None,
    )


def _read_run(workdir: Path) -> Run:
    (branch,) = read_branches(workdir / 'fort.7')
    (spectra,) = read_spectra(workdir / 'fort.9')
    return Run(
        name=workdir.name,
        branch=_with_torus_points(branch, spectra),
        solutions=read_solutions(workdir / 'fort.8'),
        spectra=spectra,
    )


def _with_torus_points(branch: Branch, spectra: list[Spectrum]) -> Branch:
    """Correct the type of torus bifurcations that AUTO takes for doublings.

    AUTO ignores a small imaginary part. But one real multiplier passes -1 at a
    period doubling, and a complex pair at a torus bifurcation. The pair is
    close to -1 if the unbalances are opposite: the motion then has a symmetry
    that suppresses period doubling.
    """
    types = branch.types.copy()
    for spectrum in spectra:
        critical = min(spectrum.values, key=lambda value: abs(value + 1))
        if type_name(int(types[spectrum.index])) == 'PD' and critical.imag:
            types[spectrum.index] = _TORUS
    return dataclasses.replace(branch, types=types)


class _Recorder:
    """Runs AUTO in the result directory of a case and records each run."""

    def __init__(self, study: Study, case: Case, directory: Path) -> None:
        self.study = study
        self.case = case
        self.directory = directory
        self.model = MODELS[study.model]
        self.unbalanced = study.executable()
        self.balanced = study.executable(balanced=True)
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
        ends: Sequence[SpecialPoint] = (),
    ) -> Run:
        """Follow a branch from the start point given in the constants.

        It stops at the points `ends`, where it returns to its parent.

        If AUTO missed a point, the run is repeated with smaller steps. The
        progress is logged.
        """
        model = self.balanced if balanced else self.unbalanced
        workdir = self.directory / name
        values = constants.values()
        solutions = self.directory / start.name / 'fort.8' if start else None
        for repeats in range(_REPEATS + 1):
            shutil.rmtree(workdir, ignore_errors=True)  # the previous attempt
            again = ', again with a smaller step: AUTO missed a point'
            _LOG.info('\n%s%s', name, again if repeats else '')
            result = _run_to_parent(
                model,
                constants.updated(
                    DSMAX=values['DSMAX'] * _SMALLER**repeats,
                    NMX=round(values['NMX'] / _SMALLER**repeats),
                ),
                workdir,
                start=solutions,
                ends=ends,
            )
            if not result.branch.periodic or not (
                result.misses_bifurcation()
                or result.goes_round()
                or result.turns_back()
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

    def rest(self) -> list[float]:
        """Return the equilibrium of the balanced rotor at the first speed."""
        parameters = self.case.parameters(
            speed=self.study.first_speed, unbalance=0
        )
        return equilibrium(
            self.balanced,
            parameter_list(parameters),
            journals=self.model.journals,
        )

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
                for name in (self.unbalanced, self.balanced)
            },
        }
        (self.directory / 'result.json').write_text(
            json.dumps(content, indent=2) + '\n', encoding='utf-8'
        )


class _ReturnedError(Exception):
    """A branch is back at its parent, at this number of its folds."""

    def __init__(self, folds: int) -> None:
        super().__init__(folds)
        self.folds = folds


def _run_to_parent(
    model: str,
    constants: Constants,
    workdir: Path,
    *,
    start: Path | None,
    ends: Sequence[SpecialPoint],
) -> Run:
    """Run AUTO, and stop where the branch returns to its parent.

    AUTO should report a branch point there, but this is a fold as well. If it
    reports only the fold, it follows the branch back. The run is then stopped
    and repeated up to this fold. Another branch can cross on the way; the run
    ends there too, because AUTO can leave such a point on either branch.
    """
    log = _progress_logger()

    def watch(branch: Branch) -> None:
        log(branch)
        folds = [p for p in branch.special_points() if p.type == 'LP']
        for number, fold in enumerate(folds, start=1):
            if fold.index > _SAME_FOLD and any(
                same_place(fold, end) for end in ends
            ):
                raise _ReturnedError(number)

    stop = ['BP1'] if ends else []
    try:
        run(
            model,
            constants.updated(STOP=stop),
            workdir,
            start=start,
            watch=watch,
        )
        watch(_read_run(workdir).branch)
    except _ReturnedError as returned:
        shutil.rmtree(workdir)
        run(
            model,
            constants.updated(STOP=[*stop, f'LP{returned.folds}']),
            workdir,
            start=start,
        )
    return _read_run(workdir)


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
        known = max(known, len(branch))  # a repeated run begins again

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
    their Hopf points. Otherwise these are the motions with the period of the
    rotation and the branches of doubled period.
    """
    recorder = _Recorder(study, case, directory)
    if case.unbalance == 0:
        equilibria = _follow_equilibria(recorder)
        _follow_whirl(recorder, equilibria, settings)
    else:
        rotations = _follow_rotation(recorder, settings)
        _follow_doublings(recorder, rotations, settings)
    return read_result(directory)


def integrate(directory: Path, settings: IntegrationSettings) -> Result:
    """Add the motions in the gaps between the branches of a stored case."""
    result = read_result(directory)
    if not (gaps := result.gaps()):
        return result
    study, case = result.study, result.case
    model = MODELS[study.model]
    parameters = case.parameters(
        speed=study.first_speed, unbalance=case.unbalance
    )
    measures = (ECCENTRICITY, *model.measures)
    system = System(
        model=study.executable(),
        parameters=tuple(parameter_list(parameters)),
        names=tuple(PARAMETER_NAMES[number] for number in measures),
        largest_eccentricity=study.stop_eccentricity,
    )
    motions = fill_gaps(system, gaps, settings)
    motions.save(directory / _MOTIONS)
    return dataclasses.replace(result, motions=motions)


def _follow_equilibria(recorder: _Recorder) -> Run:
    study, case = recorder.study, recorder.case
    return recorder.run(
        'equilibria',
        _EQUILIBRIA.updated(
            # The conical share is that of a motion.
            ICP=[
                SPEED,
                ECCENTRICITY,
                *(m for m in recorder.model.measures if m != CONICAL_SHARE),
            ],
            NDIM=recorder.model.states,
            U=dict(enumerate(recorder.rest(), start=1)),
            PAR=case.parameters(speed=study.first_speed, unbalance=0),
            UZSTOP={SPEED: study.last_speed},
        ),
        balanced=True,
    )


def _limits(study: Study) -> dict[int, float | tuple[float, ...]]:
    # The lower speed stops a branch that goes back beyond its start.
    return {
        SPEED: (study.first_speed / 2, study.last_speed),
        ECCENTRICITY: study.stop_eccentricity,
    }


def _follow_whirl(
    recorder: _Recorder, equilibria: Run, settings: Settings
) -> None:
    for i, hopf in enumerate(equilibria.points('HB')):
        recorder.run(
            _numbered('whirl', i),
            settings.constants(recorder.model).updated(
                NDIM=recorder.model.states,
                IRS=hopf.label,
                UZSTOP=_limits(recorder.study),
            ),
            balanced=True,
            start=equilibria,
        )


def _follow_rotation(recorder: _Recorder, settings: Settings) -> list[Run]:
    """Follow the motions of the unbalanced rotor.

    The start is the balanced rotor at rest, for which the solution is known
    exactly. Its unbalance is increased first, and then the speed.

    A branch point occurs if the unbalances are opposite. The journals have the
    same path before it, and different paths on the branch that begins there.
    That branch stands for two, with the journals exchanged.
    """
    study, case = recorder.study, recorder.case
    orbits = settings.constants(recorder.model)
    workdir = recorder.directory / 'unbalance'
    run(
        recorder.unbalanced,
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
    rotation = recorder.run(
        'rotation',
        orbits.updated(
            IRS=unbalanced.branch.special_points()[-1].label,
            PAR={UNBALANCE: case.unbalance},  # AUTO stops within its tolerance
            UZSTOP=_limits(study),
        ),
        start=unbalanced,
    )
    others: list[Run] = []
    if recorder.model.journals > 1:
        for _, point in _branching_points([rotation], 'BP', others):
            constants = orbits.updated(IRS=point.label, UZSTOP=_limits(study))
            others.append(
                recorder.run(
                    _numbered('rotation', len(others) + 1),
                    _switched(recorder, constants, rotation, point),
                    start=rotation,
                    ends=rotation.points('BP'),
                )
            )
    return [rotation, *others]


def _switched(
    recorder: _Recorder, constants: Constants, parent: Run, point: SpecialPoint
) -> Constants:
    """Return the constants to follow the other branch at a branch point.

    AUTO stores one direction there, which can be that of either branch. A few
    steps show where it goes. On one branch the journals have equal paths.
    """
    steps = 20

    def equal_paths(branch: Branch, index: int) -> bool:
        i = min(index, len(branch) - 1)
        difference = branch['eccentricity1'][i] - branch['eccentricity2'][i]
        return abs(difference) < _EQUAL_PATHS

    workdir = recorder.directory / 'switch'
    shutil.rmtree(workdir, ignore_errors=True)
    result = run(
        recorder.unbalanced,
        constants.updated(ISW=-1, NMX=steps),
        workdir,
        start=recorder.directory / parent.name / 'fort.8',
    )
    same = equal_paths(result.branches[0], steps) == equal_paths(
        parent.branch, point.index + steps
    )
    return constants.updated(ISW=1 if same else -1)


def _follow_doublings(
    recorder: _Recorder, parents: list[Run], settings: Settings
) -> None:
    """Follow the branches of doubled period, level by level."""
    for level in range(1, recorder.study.doublings + 1):
        children: list[Run] = []
        for parent, point in _branching_points(parents, 'PD', children):
            children.append(
                recorder.run(
                    _numbered(f'period-{2**level}', len(children)),
                    settings.doubled(recorder.model, level).updated(
                        IRS=point.label,
                        ISW=-1,
                        UZSTOP=_limits(recorder.study),
                    ),
                    start=parent,
                    ends=parent.points('PD'),
                )
            )
        parents = children


def _branching_points(
    parents: list[Run], kind: str, children: list[Run]
) -> Iterator[tuple[Run, SpecialPoint]]:
    """Yield the points of a type where no child ends yet.

    A doubled branch usually connects two period doublings of its parent.
    `children` grows while this iterates.
    """
    for parent in parents:
        for point in parent.points(kind):
            ends = [p for child in children for p in child.points('BP', 'LP')]
            if not any(same_place(point, end) for end in ends):
                yield parent, point


def same_place(a: SpecialPoint, b: SpecialPoint) -> bool:
    """Tell whether two special points are the same one, on two branches.

    Near a period doubling the eccentricity ratio changes with the amplitude of
    the doubled motion, but the speed and the norm only with its square.
    """
    return all(
        abs(a.values[name] - b.values[name]) < 1e-4 * abs(a.values[name])
        for name in ('speed', 'L2-NORM')
    )


def _numbered(name: str, index: int) -> str:
    return name if index == 0 else f'{name}-no{index + 1}'
