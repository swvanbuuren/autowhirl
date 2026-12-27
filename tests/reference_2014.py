"""Results of 2014 for the symmetric rotor on short bearings.

`reference/symmetric_2014.csv` holds the branches of 61 cases that differ in
load and unbalance, all with kappa = 1/2 (L/D = 1). It was made from the
original AUTO files by `tools/extract_reference.py`, which keeps the special
points and as many ordinary points as needed: straight lines between the
points stay within 2e-4 of the original curve.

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
