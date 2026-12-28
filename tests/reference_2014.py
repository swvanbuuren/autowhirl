"""Results of 2014 for the symmetric rotor on short bearings.

`reference/symmetric_2014.csv` holds the branches of 61 cases that differ in
load and unbalance, all with kappa = 1/2 (L/D = 1). It holds the special points
of the original AUTO files and as many ordinary points as needed: straight
lines between the points stay within 2e-4 of the original curve. In the
balanced cases the stability is that of the rotor alone, from the multipliers.
The script that made it is in the git history (commit 072ebd7).

Points with an eccentricity above 0.99 are unphysical: do not compare with
them.
"""

import csv
import itertools
from pathlib import Path

import numpy as np

from autowhirl.branch import Branch

FILE = Path(__file__).parent / 'reference' / 'symmetric_2014.csv'


def load_case(load: float, unbalance: float) -> list[Branch]:
    """Return the branches of one case, with columns speed, eccentricity."""
    with FILE.open(encoding='utf-8', newline='') as file:
        rows = [
            row
            for row in csv.DictReader(file)
            if (float(row['load']), float(row['unbalance']))
            == (load, unbalance)
        ]
    columns = ('speed', 'eccentricity')
    branches = []
    for number, group in itertools.groupby(rows, lambda r: int(r['branch'])):
        points = list(group)
        types = np.array([int(p['type']) for p in points], dtype=np.int64)
        branches.append(
            Branch(
                number=number,
                periodic=points[0]['periodic'] == '1',
                columns=columns,
                stable=np.array([p['stable'] == '1' for p in points]),
                types=types,
                labels=np.cumsum(types != 0) * (types != 0),
                data=np.array([[float(p[c]) for c in columns] for p in points]),
            )
        )
    return branches


def all_cases() -> list[tuple[float, float]]:
    """Return load and unbalance of all cases."""
    with FILE.open(encoding='utf-8', newline='') as file:
        rows = csv.DictReader(file)
        return sorted({(float(r['load']), float(r['unbalance'])) for r in rows})


def bifurcations(branches: list[Branch]) -> list[tuple[str, float, float]]:
    """Return type, speed and eccentricity of each bifurcation, once.

    A branch of doubled period begins and ends at a period doubling of its
    parent. AUTO also reports a branch point or a fold there, but not always.
    """
    points = [
        (p.type, p.values['speed'], p.values['eccentricity'])
        for branch in branches
        for p in branch.special_points()
        if p.type in {'HB', 'PD', 'TR', 'LP'}
        and p.values['eccentricity'] < 0.99
    ]
    doublings = [p[1:] for p in points if p[0] == 'PD']
    return [
        point
        for point in points
        if point[0] != 'LP'
        or not any(np.allclose(point[1:], d, rtol=1e-3) for d in doublings)
    ]


def missing(
    expected: list[tuple[str, float, float]],
    found: list[tuple[str, float, float]],
) -> list[tuple[str, float, float]]:
    """Return the expected bifurcations that were not found within 0.1 %."""
    return [
        (kind, speed, eccentricity)
        for kind, speed, eccentricity in expected
        if not any(
            kind == other
            and np.allclose((speed, eccentricity), values, rtol=1e-3, atol=0)
            for other, *values in found
        )
    ]
