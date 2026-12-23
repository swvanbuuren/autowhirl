"""End-to-end toolchain check with the AUTO demo model "ab".

The C++ model runs in AUTO from Python, the branch is read back, and the
folds and Hopf points are compared with values computed independently here.
"""

import itertools
import math

import numpy as np
import pytest

from autowhirl import _core
from autowhirl.auto import Constants, run

B, BETA = 14.0, 1.5  # PAR(2), PAR(3), as set by the model's stpnt

CONSTANTS = Constants(
    NDIM=2, IPS=1, IRS=0, ILP=1, ICP=[1],
    NTST=50, NCOL=4, IAD=3, ISP=1, ISW=1, IPLT=0, NBC=0, NINT=0,
    NMX=400, NPR=400, MXBF=10, IID=2, ITMX=8, ITNW=5, NWTN=3, JAC=0,
    EPSL=1e-7, EPSU=1e-7, EPSS=1e-5,
    DS=0.01, DSMIN=1e-4, DSMAX=0.02, IADS=1,
    NPAR=3, UZSTOP={1: 0.25},
)  # fmt: skip


def damkoehler(u1: float) -> float:
    """D on the steady-state branch, parametrised by u1."""
    u2 = B * u1 / (1 + BETA)
    return u1 * math.exp(-u2) / (1 - u1)


def trace(u1: float) -> float:
    """Trace of the Jacobian on the steady-state branch."""
    return -2 - BETA - u1 / (1 - u1) + B * u1


def determinant(u1: float) -> float:
    """Determinant of the Jacobian on the steady-state branch."""
    return (-1 - u1 / (1 - u1)) * (-1 - BETA + B * u1) + B * u1**2 / (1 - u1)


def roots(function, n: int = 2000) -> list[float]:
    """All sign changes of a function on (0, 1), refined by bisection."""
    grid = np.linspace(1e-6, 1 - 1e-6, n)
    found = []
    for a, b in itertools.pairwise(grid):
        if function(a) * function(b) < 0:
            for _ in range(60):
                mid = 0.5 * (a + b)
                if function(a) * function(mid) <= 0:
                    b = mid
                else:
                    a = mid
            found.append(0.5 * (a + b))
    return found


def expected_points() -> dict[str, list[float]]:
    folds = [damkoehler(u1) for u1 in roots(determinant)]
    # trace = 0 with a negative determinant is a neutral saddle, not a Hopf
    hopf = [damkoehler(u1) for u1 in roots(trace) if determinant(u1) > 0]
    return {'LP': folds, 'HB': hopf}


def test_cpp_rhs_matches_python():
    u, par = (0.3, 1.2), (0.05, B, BETA)
    reaction = par[0] * (1 - u[0]) * math.exp(u[1])
    expected = (-u[0] + reaction, -u[1] + B * reaction - BETA * u[1])
    assert _core.ab_rhs(u, par) == pytest.approx(expected, rel=1e-15)


def test_auto_finds_folds_and_hopf_point(tmp_path):
    result = run('ab', CONSTANTS, workdir=tmp_path / 'ab')
    assert len(result.branches) == 1
    special = result.branches[0].special_points()
    found = {
        kind: [p.values['PAR(1)'] for p in special if p.type == kind]
        for kind in ('LP', 'HB')
    }
    expected = expected_points()
    assert len(expected['LP']) == 2
    assert len(expected['HB']) == 1
    for kind in ('LP', 'HB'):
        assert sorted(found[kind]) == pytest.approx(
            sorted(expected[kind]), rel=1e-6
        )
    assert special[-1].type == 'UZ'
    assert special[-1].values['PAR(1)'] == pytest.approx(0.25)
