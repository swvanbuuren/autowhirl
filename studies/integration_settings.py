"""How the settings of the integration in time change the motions it finds.

Run it with `mise run accuracy:integration`; docs/numerics/integration.md
discusses the table.
"""

import itertools
import shutil
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

import numpy as np

from autowhirl.integration import IntegrationSettings, Motions
from autowhirl.study import Case, Study, calculate, integrate

STUDY = Study.read(Path(__file__).with_name('sym-short.toml'))
OUTPUT = Path('build/accuracy-integration')
# Quasi-periodic motion after a fold and after a torus bifurcation, and two
# cascades of period doublings.
CASES = [
    Case(load=load, unbalance=unbalance, kappa=0.5)
    for load, unbalance in ((2, 0.2), (1, 0.3), (6, 0.4), (8, 0.4))
]
DEFAULT = IntegrationSettings()
REFERENCE = replace(DEFAULT, skipped=1000, recorded=1000, tolerance=1e-8)
SETTINGS = [
    DEFAULT,
    *(replace(DEFAULT, skipped=n, recorded=n) for n in (100, 200, 600)),
    *(replace(DEFAULT, tolerance=tolerance) for tolerance in (1e-5, 1e-7)),
]


def integrated(
    settings: IntegrationSettings, case: Case
) -> tuple[Motions, float]:
    """Integrate a copy of a case, and return the motions and the time."""
    name = f'{settings.recorded}_{settings.tolerance:g}'
    directory = OUTPUT / name / case.name
    shutil.copytree(OUTPUT / case.name, directory, dirs_exist_ok=True)
    begin = time.perf_counter()
    motions = integrate(directory, settings).motions
    if motions is None:
        raise RuntimeError(f'{case.name} has no gaps')
    return motions, time.perf_counter() - begin


def main() -> None:
    """Compare each setting with the reference and print a table."""
    with ProcessPoolExecutor(4) as pool:
        list(
            pool.map(
                calculate,
                itertools.repeat(STUDY),
                CASES,
                [OUTPUT / case.name for case in CASES],
            )
        )
        jobs = list(itertools.product([REFERENCE, *SETTINGS], CASES))
        results = list(pool.map(integrated, *zip(*jobs, strict=True)))
    rows = list(itertools.batched(results, len(CASES), strict=True))
    reference = np.concatenate([motions.types for motions, _ in rows[0]])
    print('recorded  tolerance  other type  largest exponent of  time (s)')
    print('                                 quasi-periodic motion')
    for settings, row in zip([REFERENCE, *SETTINGS], rows, strict=True):
        types = np.concatenate([motions.types for motions, _ in row])
        exponents = np.concatenate([motions.exponents for motions, _ in row])
        differ = np.count_nonzero(types != reference)
        quasi = np.abs(exponents[types == 'quasi-periodic']).max()
        print(
            f'{settings.recorded:8}  {settings.tolerance:9g}  '
            f'{differ:3} of {len(types)}  {quasi:19.4f}  '
            f'{sum(seconds for _, seconds in row):8.0f}'
        )


if __name__ == '__main__':
    main()
