"""Settings study: how the numerical settings change the bifurcation speeds.

Each setting is varied on its own, and the speeds are compared with those of
a run with a much finer mesh and tolerance. The results are discussed in
docs/numerics/accuracy.md.

Run with `mise run accuracy`.
"""

import dataclasses
import itertools
import os
import time
import warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from autowhirl.auto import AutoError
from autowhirl.branch import SpecialPoint
from autowhirl.study import (
    Case,
    Result,
    Settings,
    Study,
    calculate,
    same_place,
)

OUTPUT = Path('build/accuracy')
STUDY = Study.read(Path('studies/sym-short.toml')).updated(doublings=1)
CASES = tuple(
    Case(load=load, unbalance=unbalance, kappa=STUDY.kappa)
    for load, unbalance in ((1, 0), (2, 0.1), (2, 0.2), (6, 0.4), (8, 0.3))
)
REFERENCE = Settings(intervals=240, tolerance=1e-8)
VARIATIONS = {
    'intervals': (20, 40, 80, 160),
    'tolerance': (1e-5, 1e-6, 1e-7, 1e-8),
    'largest_step': (0.2, 0.1, 0.05, 0.025),
}

type Points = list[tuple[str, float, float]]


def bifurcations(
    study: Study,
    case: Case,
    settings: Settings,
    directory: Path,
    types: tuple[str, ...] = ('PD', 'TR', 'LP'),
) -> tuple[Points, float]:
    """Return the bifurcations of the orbits, and the time in seconds."""
    start = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')  # coarse settings are meant to fail
        try:
            result = calculate(
                study, case, directory / case.name, settings=settings
            )
        except AutoError:
            return [], time.perf_counter() - start
    points = [
        (p.type, p.values['speed'], p.values['eccentricity'])
        for run in result.runs
        if run.branch.periodic
        for p in run.points(*types)
        # A fold or branch point where a branch ends is not always reported.
        if p.type not in {'LP', 'BP'} or not _is_doubling(p, result)
    ]
    return points, time.perf_counter() - start


def _is_doubling(point: SpecialPoint, result: Result) -> bool:
    return any(
        same_place(point, doubling)
        for run in result.runs
        for doubling in run.points('PD')
    )


def shifts(points: Points, reference: Points) -> list[float | None]:
    """Return the relative change of each speed, None for a missing point."""
    return [
        min(
            (
                abs(speed / expected - 1)
                for other, speed, eccentricity in points
                if kind == other
                and abs(eccentricity - height) < 0.01
                and abs(speed / expected - 1) < 0.05
            ),
            default=None,
        )
        for kind, expected, height in reference
    ]


def _run(job: tuple[Settings, Case]) -> tuple[Points, float]:
    settings, case = job
    name = '_'.join(f'{v:g}' for v in dataclasses.astuple(settings))
    return bifurcations(STUDY, case, settings, OUTPUT / name)


def main() -> None:
    """Run all variations and print one line per setting."""
    default = Settings()
    settings = [
        REFERENCE,
        *(
            dataclasses.replace(default, **{name: value})
            for name, values in VARIATIONS.items()
            for value in values
        ),
    ]
    unique = list(dict.fromkeys(settings))  # the default occurs three times
    jobs = list(itertools.product(unique, CASES))
    with ProcessPoolExecutor(os.process_cpu_count()) as pool:
        results = dict(zip(jobs, pool.map(_run, jobs), strict=True))
    print('intervals  tolerance  step   largest shift  missing  time (s)')
    for setting in unique:
        found = [
            shift
            for case in CASES
            for shift in shifts(
                results[setting, case][0], results[REFERENCE, case][0]
            )
        ]
        largest = max(shift for shift in found if shift is not None)
        seconds = sum(results[setting, case][1] for case in CASES)
        print(
            f'{setting.intervals:9} {setting.tolerance:10.0e} '
            f'{setting.largest_step:5g} {largest:15.1e} '
            f'{found.count(None):4} of {len(found)} {seconds:9.1f}'
        )


if __name__ == '__main__':
    main()
