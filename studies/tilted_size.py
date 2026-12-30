"""Size study of the Galerkin bearing with a tilted journal.

The size is the number of harmonics N, axial functions M and cross-sections K.
The bifurcation speeds of the misaligned rotor with contact are compared with
those of a much larger size, and so is the speed at which the conical whirl
reaches the largest eccentricity ratio. The executables for all sizes come from
the CMake target `tilted-sizes`. The results are discussed in
docs/numerics/accuracy.md.

Run with `mise run accuracy:tilted`.
"""

import itertools
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from accuracy import Points, bifurcations, shifts

from autowhirl.auto.runner import BIN_DIR_VARIABLE
from autowhirl.study import Case, Contact, Settings, Study, read_result

BINARIES = Path('build/release/tilted-sizes').resolve()
OUTPUT = Path('build/accuracy-tilted')
# All bifurcations of these cases are below the last speed.
STUDY = Study.read(Path('studies/mis-galerkin.toml')).updated(
    contact=Contact(), tilted_film=True, last_speed=8.0
)
WHIRL, *_ = CASES = tuple(
    Case(
        load=load,
        unbalance=unbalance,
        phase=phase,
        kappa=STUDY.kappa,
        rotor=STUDY.rotor,
        contact=STUDY.contact,
        tilted_film=True,
    )
    for load, unbalance, phase in (
        (1, 0, 0),
        (2, 0.1, 0),
        (2, 0.3, 90),
        (2, 0.3, 180),
    )
)
REFERENCE = '24-12-12'
SIZES = (REFERENCE, '12-8-8', '16-6-8', '16-8-6', '16-8-8', '16-10-8', '20-8-8')


def _run(job: tuple[str, Case]) -> tuple[Points, float]:
    size, case = job
    os.environ[BIN_DIR_VARIABLE] = str(BINARIES / size)
    return bifurcations(
        STUDY, case, Settings(), OUTPUT / size, ('PD', 'TR', 'LP', 'BP')
    )


def _limit_speed(size: str) -> float:
    """Return the speed at which the conical whirl reaches its limit."""
    conical = read_result(OUTPUT / size / WHIRL.name).runs[-1].branch
    return conical['speed'][-1]


def main() -> None:
    """Run all sizes and print one line per size."""
    jobs = list(itertools.product(SIZES, CASES))
    with ProcessPoolExecutor(os.process_cpu_count()) as pool:
        results = dict(zip(jobs, pool.map(_run, jobs), strict=True))
    print('  N  M  K  largest shift  conical limit  missing  time (s)')
    for size in SIZES:
        found = [
            shift
            for case in CASES
            for shift in shifts(
                results[size, case][0], results[REFERENCE, case][0]
            )
        ]
        largest = max(shift for shift in found if shift is not None)
        limit = _limit_speed(size) / _limit_speed(REFERENCE) - 1
        seconds = sum(results[size, case][1] for case in CASES)
        harmonics, axial, sections = size.split('-')
        print(
            f'{harmonics:>3} {axial:>2} {sections:>2} {largest:14.1e} '
            f'{limit:14.1e} {found.count(None):3} of {len(found)} '
            f'{seconds:9.1f}'
        )


if __name__ == '__main__':
    main()
