"""Extract the 2014 results of the symmetric rotor into tests/reference/.

Usage: uv run python tools/extract_reference.py

Needs the 2014 files in `archive/`, which are not in the repository.
"""

import csv
import itertools
import re
from pathlib import Path

import numpy as np
import numpy.typing as npt

from autowhirl.auto import read_branches, read_spectra
from autowhirl.branch import Branch, Spectrum

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / 'archive' / 'impedance' / 'align' / 'results'
OUTPUT = ROOT / 'tests' / 'reference' / 'symmetric_2014.csv'
TOLERANCE = 2e-4
NDIM = 6
REGULAR_POINT = 4


def stability(
    branch: Branch, spectra: list[Spectrum], unbalance: float
) -> npt.NDArray[np.bool_]:
    """Return the stability of the rotor at each point.

    Without unbalance, the oscillator that generates the unbalance force
    rests in its unstable origin. AUTO then counts two unstable eigenvalues
    or multipliers that say nothing about the rotor.
    """
    if unbalance > 0:
        assert branch.stable is not None
        return branch.stable
    count = np.zeros(len(branch), dtype=np.int64)
    for spectrum in spectra:
        count[spectrum.index] = spectrum.stable
    if count[0] == 0:  # no multipliers at the start from a Hopf point
        count[0] = count[1]
    return count == NDIM - 2


def needed(
    curve: npt.NDArray[np.float64], keep: npt.NDArray[np.bool_]
) -> npt.NDArray[np.bool_]:
    """Add points to `keep` until lines between them follow the curve.

    This is the Ramer-Douglas-Peucker algorithm.
    """
    keep = keep.copy()
    fixed = np.flatnonzero(keep).tolist()
    spans = list(itertools.pairwise(fixed))
    while spans:
        first, last = spans.pop()
        if last - first < 2:
            continue
        chord = curve[last] - curve[first]
        offset = curve[first + 1 : last] - curve[first]
        length = max(float(chord @ chord), np.finfo(np.float64).tiny)
        along = np.clip(offset @ chord / length, 0, 1)
        distance = np.hypot(*(offset - np.outer(along, chord)).T)
        farthest = int(np.argmax(distance))
        if distance[farthest] > TOLERANCE:
            middle = first + 1 + farthest
            keep[middle] = True
            spans += [(first, middle), (middle, last)]
    return keep


def case_rows(directory: Path) -> list[list[str]]:
    """Return the CSV rows of one result directory."""
    match = re.fullmatch(r'f0=(.+)_a=(.+)', directory.name)
    assert match is not None
    load, unbalance = match.groups()
    (branch_file,) = directory.glob('b.*')
    (diagnostics_file,) = directory.glob('d.*')
    rows = []
    for number, (branch, spectra) in enumerate(
        zip(
            read_branches(branch_file),
            read_spectra(diagnostics_file),
            strict=True,
        ),
        start=1,
    ):
        stable = stability(branch, spectra, float(unbalance))
        types = np.where(branch.types == REGULAR_POINT, 0, branch.types)
        curve = np.column_stack([branch['omega'], branch['PAR(13)']])
        keep = types != 0
        keep[[0, -1]] = True
        changes = np.flatnonzero(np.diff(stable))
        keep[changes] = keep[changes + 1] = True
        rows += [
            [
                load,
                unbalance,
                str(number),
                str(int(branch.periodic)),
                str(types[i]),
                str(int(stable[i])),
                f'{curve[i, 0]:.9g}',
                f'{curve[i, 1]:.9g}',
            ]
            for i in np.flatnonzero(needed(curve, keep))
        ]
    return rows


def main() -> None:
    """Write the reference data of all cases."""
    with OUTPUT.open('w', encoding='utf-8', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(
            [
                'load', 'unbalance', 'branch', 'periodic', 'type', 'stable',
                'speed', 'eccentricity',
            ]
        )  # fmt: skip
        for directory in sorted(RESULTS.iterdir()):
            writer.writerows(case_rows(directory))


if __name__ == '__main__':
    main()
