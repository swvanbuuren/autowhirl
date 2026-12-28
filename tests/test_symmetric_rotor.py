"""The symmetric rotor on short bearings, from C++ to AUTO."""

import numpy as np
import pytest
import theory

from autowhirl import _core
from autowhirl.auto import Constants, run
from autowhirl.start import short_bearing_equilibrium

LOAD, KAPPA = 2.0, 0.5


def test_derivatives_have_one_row_per_equation():
    dfdu, dfdp = _core.sym_short_derivatives(
        (0.1, 0, 0.2, 0, 0, 0.3), (2.0, 1.0, 0.5, KAPPA)
    )
    assert dfdu.shape == (6, 6)
    assert dfdp.shape == (6, 4)
    assert dfdu[0].tolist() == [0, 1, 0, 0, 0, 0]
    assert dfdp[4].tolist() == [0.3, 0, 0, 0]  # f5 depends on the speed


# The eccentricity is 0.93 and 0.03.
@pytest.mark.parametrize('speed', [0.01, 20.0])
def test_rotor_rests_in_the_equilibrium(speed):
    x, y = short_bearing_equilibrium(speed, LOAD, KAPPA)
    f = _core.sym_short_balanced_rhs((x, 0, y, 0), (speed, LOAD, 0, KAPPA))
    # Relative to the load of 1; the rounding of the wall distance grows.
    np.testing.assert_allclose(f, 0, atol=1e-13)


@pytest.mark.parametrize(
    ('model', 'ndim'), [('sym-short-balanced', 4), ('sym-short', 6)]
)
def test_auto_finds_the_hopf_point_with_the_supplied_derivatives(
    model, ndim, tmp_path
):
    x, y = short_bearing_equilibrium(1.0, LOAD, KAPPA)
    constants = Constants(
        NDIM=ndim, IPS=1, ILP=1, ICP=[1], ISP=1, NMX=1000,
        EPSL=1e-10, EPSU=1e-10, EPSS=1e-8,
        DS=1e-3, DSMIN=1e-6, DSMAX=0.02, UZSTOP={1: 4.0},
        U={1: x, 3: y}, PAR={1: 1.0, 2: LOAD, 3: 0.0, 4: KAPPA},
    )  # fmt: skip
    (branch,) = run(model, constants, workdir=tmp_path / 'run').branches

    assert 'JAC = 1\n' in (tmp_path / 'run' / 'fort.2').read_text('utf-8')
    (hopf,) = [p for p in branch.special_points() if p.type == 'HB']
    speed, eccentricity, _ = theory.hopf(LOAD, KAPPA)
    # The tolerances of AUTO and the 11 digits of its file.
    assert hopf.values['PAR(1)'] == pytest.approx(speed, rel=1e-7)
    assert np.hypot(hopf.values['U(1)'], hopf.values['U(3)']) == pytest.approx(
        eccentricity, rel=1e-7
    )
