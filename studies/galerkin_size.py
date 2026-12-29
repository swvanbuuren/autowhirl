"""Size study: how many functions the Galerkin bearing needs.

The bifurcation speeds are compared with those of a much larger size. The
executables for all sizes come from the CMake target `galerkin-sizes`. The
results are discussed in docs/numerics/accuracy.md.

Run with `mise run accuracy:galerkin`.
"""

import itertools
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from accuracy import CASES, Points, bifurcations, shifts

from autowhirl.auto.runner import BIN_DIR_VARIABLE
from autowhirl.study import Case, Settings, Study

BINARIES = Path('build/release/galerkin-sizes').resolve()
OUTPUT = Path('build/accuracy-galerkin')
STUDY = Study.read(Path('studies/sym-galerkin.toml')).updated(doublings=1)
REFERENCE = '32-6'
SIZES = (REFERENCE, '12-4', '16-4', '20-4', '24-4', '24-3', '24-2')


def _run(job: tuple[str, Case]) -> tuple[Points, float]:
    size, case = job
    os.environ[BIN_DIR_VARIABLE] = str(BINARIES / size)
    return bifurcations(STUDY, case, Settings(), OUTPUT / size)


def main() -> None:
    """Run all sizes and print one line per size."""
    jobs = list(itertools.product(SIZES, CASES))
    with ProcessPoolExecutor(os.process_cpu_count()) as pool:
        results = dict(zip(jobs, pool.map(_run, jobs), strict=True))
    print('  N  M  largest shift  below 0.95  missing  time (s)')
    for size in SIZES:
        found = [
            (shift, eccentricity)
            for case in CASES
            for shift, (_, _, eccentricity) in zip(
                shifts(results[size, case][0], results[REFERENCE, case][0]),
                results[REFERENCE, case][0],
                strict=True,
            )
        ]
        largest = max(s for s, _ in found if s is not None)
        below = max(s for s, e in found if s is not None and e < 0.95)
        missing = sum(s is None for s, _ in found)
        seconds = sum(results[size, case][1] for case in CASES)
        harmonics, axial = size.split('-')
        print(
            f'{harmonics:>3} {axial:>2} {largest:14.1e} {below:11.1e} '
            f'{missing:3} of {len(found)} {seconds:9.1f}'
        )


if __name__ == '__main__':
    main()
