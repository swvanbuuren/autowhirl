"""End-to-end toolchain check with the AUTO demo model "ab".

The C++ model runs in AUTO from Python, the branch is read back, and the
folds and Hopf points are compared with values computed independently here.
"""

import itertools
import math

import numpy as np
import pytest

from autowhirl import _core
from autowhirl.auto import AutoError, Constants, run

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


@pytest.fixture(scope='module')
def special_points(tmp_path_factory):
    result = run('ab', CONSTANTS, workdir=tmp_path_factory.mktemp('ab'))
    (branch,) = result.branches
    return branch.special_points()


def parameters(points, kind: str) -> list[float]:
    """Sorted D of the special points of one type."""
    return sorted(p.values['PAR(1)'] for p in points if p.type == kind)


def test_binding_passes_state_and_parameters():
    d = 0.05
    assert _core.ab_rhs((0, 0), (d, B, BETA)) == [d, B * d]


def test_auto_finds_both_folds(special_points):
    expected = sorted(damkoehler(u1) for u1 in roots(determinant))
    assert parameters(special_points, 'LP') == pytest.approx(expected, rel=1e-6)


def test_auto_finds_the_hopf_point(special_points):
    # trace = 0 with a negative determinant is a neutral saddle, not a Hopf
    expected = [damkoehler(u1) for u1 in roots(trace) if determinant(u1) > 0]
    assert parameters(special_points, 'HB') == pytest.approx(expected, rel=1e-6)


def test_auto_stops_at_the_requested_value(special_points):
    assert special_points[-1].type == 'UZ'
    assert special_points[-1].values['PAR(1)'] == pytest.approx(0.25)


# SIGABRT from the bounds check in the C++ interface.
def test_wrong_number_of_states_stops_the_run(tmp_path):
    with pytest.raises(AutoError, match='exit code -6'):
        run('ab', CONSTANTS.updated(NDIM=3), workdir=tmp_path / 'ab')
