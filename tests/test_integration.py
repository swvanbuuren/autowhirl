"""The integration in time (docs/numerics/integration.md)."""

import math

import numpy as np
import pytest
from scipy.integrate import solve_ivp

from autowhirl import _core


def test_integration_agrees_with_scipy():
    # Two revolutions of a chaotic motion, with unequal journals.
    start = [0.3, 0, -0.4, 0, 0.1, 0.2, -0.5, 0, 0, 1]
    parameters = [5, 2, 0.3, 0.5, 0, 0, 0, 1.5, 2.0725, 0.01036]
    sections, maxima, others = _core.integrate(
        'mis-short', start, parameters,
        skipped=1, recorded=1, tolerance=1e-10, largest_eccentricity=0.99,
    )  # fmt: skip
    period = 2 * math.pi / 5
    expected = solve_ivp(
        lambda _, u: _core.rhs('mis-short', u, parameters),
        (0, 2 * period), start, 'DOP853', rtol=1e-11, atol=1e-12,
        t_eval=np.linspace(period, 2 * period, 2001),
    ).y  # fmt: skip
    np.testing.assert_allclose(sections[0], expected[:, -1], atol=1e-8)

    x, y = expected[[0, 4]], expected[[2, 6]]
    # Largest values at the steps, which are 100 times longer than here.
    assert maxima[0, 1:] == pytest.approx(np.hypot(x, y).max(1), rel=1e-3)
    vx, vy = expected[[1, 5]], expected[[3, 7]]
    conical = np.mean(np.diff(vx, axis=0) ** 2 + np.diff(vy, axis=0) ** 2)
    whole = 4 * np.mean(vx**2 + vy**2)
    assert others[0, 0] == pytest.approx(conical / whole, rel=1e-2)


def test_only_models_with_unbalance_can_be_integrated():
    with pytest.raises(ValueError, match='with unbalance'):
        _core.integrate(
            'sym-short-balanced', [0, 0, 0, 0], [1, 1, 0, 0.5],
            skipped=0, recorded=1, tolerance=1e-6, largest_eccentricity=0.99,
        )  # fmt: skip
