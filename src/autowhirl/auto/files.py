"""Readers for AUTO-07p output files.

They read both AUTO's own names (`fort.7`, `fort.8`, `fort.9`) and the files
that AUTO's scripts make of them (`b.*`, `s.*`, `d.*`).
"""

import re
from collections.abc import Mapping
from pathlib import Path

import numpy as np

from autowhirl.branch import Branch, Solution, Spectrum, type_name

# Fortran drops the 'E' when an exponent needs three digits: 1.0+100.
_MISSING_E = re.compile(r'(?<=\d)([+-]\d{3})$')
# Column names start here in the header line and take 19 characters each.
_NAMES_START, _NAME_WIDTH = 20, 19
_CONSTANT = re.compile(r'\b(IPS|ISP|ISW) *= *(-?\d+)')
_SPECTRUM = re.compile(
    r' *(?P<branch>\d+) +(?P<point>\d+) +(?:Eigenvalue|Multiplier)'
    r'(?:s *: +Stable: *(?P<stable>\d+)|'
    r' *\d+:? +(?P<real>\S+) +(?P<imag>\S+))'
)
# AUTO's point numbers in fort.9 start again at 1 after this one.
_LAST_POINT = 9999


def _float(text: str) -> float:
    return float(_MISSING_E.sub(r'E\1', text))


def read_branches(path: Path) -> list[Branch]:
    """Read all branches from a branch file (`fort.7` or `b.*`).

    Each branch starts with a header block of lines beginning with `0`; the
    last header line names the columns. Data lines hold the branch number,
    point number (negative when stable), type code, label and the values.
    """
    branches: list[Branch] = []
    constants: dict[str, int] = {}
    columns: tuple[str, ...] = ()
    rows: list[list[str]] = []

    def finish() -> None:
        if rows:
            branches.append(
                _make_branch(
                    columns, rows, has_stability=_has_stability(constants)
                )
            )
            rows.clear()

    for line in path.read_text(encoding='utf-8').splitlines():
        fields = line.split()
        if not fields:
            continue
        if fields[0] != '0':
            rows.append(fields)
            continue
        finish()
        if fields[1:4] == ['PT', 'TY', 'LAB']:
            columns = tuple(
                line[i : i + _NAME_WIDTH].strip()
                for i in range(_NAMES_START, len(line.rstrip()), _NAME_WIDTH)
            )
        else:  # only the first branch of a run lists the constants
            constants |= {k: int(v) for k, v in _CONSTANT.findall(line)}
    finish()
    return branches


def _has_stability(constants: Mapping[str, int]) -> bool:
    """Whether AUTO computes stability in a run with these constants."""
    if abs(constants.get('ISW', 1)) > 1:  # curve in two or more parameters
        return False
    match constants.get('IPS', 1):
        case 1 | -1 | 11:
            return True
        case 2 | 7 | 12:
            return constants.get('ISP', 2) != 0
        case _:
            return False


def _make_branch(
    columns: tuple[str, ...], rows: list[list[str]], *, has_stability: bool
) -> Branch:
    if any(len(row) != 4 + len(columns) for row in rows):
        raise ValueError('branch file row does not match its header')
    numbers = {int(row[0]) for row in rows}
    if len(numbers) != 1:
        raise ValueError(f'several branch numbers under one header: {numbers}')
    number = numbers.pop()
    return Branch(
        number=abs(number),
        periodic=number < 0,
        columns=columns,
        stable=np.array([int(row[1]) < 0 for row in rows], dtype=np.bool_)
        if has_stability
        else None,
        types=np.array([int(row[2]) for row in rows], dtype=np.int64),
        labels=np.array([int(row[3]) for row in rows], dtype=np.int64),
        data=np.array(
            [[_float(v) for v in row[4:]] for row in rows], dtype=np.float64
        ).reshape(len(rows), len(columns)),
    )


def read_solutions(path: Path) -> list[Solution]:
    """Read all labelled solutions from a solution file (`fort.8` or `s.*`).

    Each solution starts with a line of integers that gives its size. Then
    follow the time and states of every mesh point, the branch direction
    (only at some points, not read here) and the parameters.
    """
    lines = path.read_text(encoding='utf-8').splitlines()
    solutions: list[Solution] = []
    start = 0
    while start < len(lines):
        header = [int(field) for field in lines[start].split()]
        branch, _, code, label, _, _, points, width, length = header[:9]
        n_parameters = header[11]
        body = lines[start + 1 : start + 1 + length]
        values = [_float(v) for line in body for v in line.split()]
        mesh = np.array(values[: points * width], dtype=np.float64).reshape(
            points, width
        )
        solutions.append(
            Solution(
                branch=abs(branch),
                label=label,
                type=type_name(code),
                time=mesh[:, 0],
                states=mesh[:, 1:],
                parameters=np.array(values[-n_parameters:], dtype=np.float64),
            )
        )
        start += 1 + length
    return solutions


def read_spectra(path: Path) -> list[list[Spectrum]]:
    """Read eigenvalues or multipliers from `fort.9` or `d.*`, per branch.

    AUTO writes several spectra for one point when it repeats a step or
    locates a special point; the last one belongs to the final solution.
    """
    branches: list[dict[int, tuple[int, list[complex]]]] = []
    branch = point = index = 0
    with path.open(encoding='utf-8') as file:
        for match in filter(None, map(_SPECTRUM.match, file)):
            if match['stable'] is None:
                branches[-1][index][1].append(
                    complex(_float(match['real']), _float(match['imag']))
                )
                continue
            previous = (branch, point)
            branch, point = int(match['branch']), int(match['point'])
            if previous == (branch, _LAST_POINT) and point == 1:
                index += 1
            elif previous[0] == branch and point >= previous[1]:
                index += point - previous[1]
            else:
                branches.append({})
                index = point - 1
            branches[-1][index] = (int(match['stable']), [])
    return [
        [
            Spectrum(
                index=i,
                stable=stable,
                values=np.array(values, dtype=np.complex128),
            )
            for i, (stable, values) in spectra.items()
        ]
        for spectra in branches
    ]
