"""Readers for AUTO-07p output files."""

import re
from pathlib import Path

import numpy as np

from autowhirl.branch import Branch

# Fortran drops the 'E' when an exponent needs three digits: 1.0+100.
_MISSING_E = re.compile(r'(?<=\d)([+-]\d{3})$')


def _float(text: str) -> float:
    return float(_MISSING_E.sub(r'E\1', text))


def read_branches(path: Path) -> list[Branch]:
    """Read all branches from a branch file (`fort.7` or `b.*`).

    Each branch starts with a header block of lines beginning with `0`; the
    last header line names the columns. Data lines hold the branch number,
    point number (negative when stable), type code, label and the values.
    """
    branches: list[Branch] = []
    columns: tuple[str, ...] = ()
    rows: list[list[str]] = []

    def finish() -> None:
        if rows:
            branches.append(_make_branch(columns, rows))
            rows.clear()

    for line in path.read_text(encoding='utf-8').splitlines():
        fields = line.split()
        if not fields:
            continue
        if fields[0] == '0':
            finish()
            if len(fields) > 3 and fields[1:4] == ['PT', 'TY', 'LAB']:
                columns = tuple(fields[4:])
            continue
        rows.append(fields)
    finish()
    return branches


def _make_branch(columns: tuple[str, ...], rows: list[list[str]]) -> Branch:
    if any(len(row) != 4 + len(columns) for row in rows):
        raise ValueError('branch file row does not match its header')
    numbers = {int(row[0]) for row in rows}
    if len(numbers) != 1:
        raise ValueError(f'several branch numbers under one header: {numbers}')
    point = np.array([int(row[1]) for row in rows], dtype=np.int64)
    return Branch(
        number=numbers.pop(),
        columns=columns,
        points=np.abs(point),
        stable=point < 0,
        types=np.array([int(row[2]) for row in rows], dtype=np.int64),
        labels=np.array([int(row[3]) for row in rows], dtype=np.int64),
        data=np.array(
            [[_float(v) for v in row[4:]] for row in rows], dtype=np.float64
        ).reshape(len(rows), len(columns)),
    )
