import numpy as np
import pytest
from scipy.optimize import brentq

from autowhirl.characteristics import characteristics


@pytest.mark.parametrize(
    ('bearing', 'load', 'sign_change'),
    [
        ('short', 0.79, 0.66),
        ('long', 0.883, 0.785),
        ('galerkin', 0.925, 0.745),
    ],
)
def test_characteristics_equal_figures_of_thesis(bearing, load, sign_change):
    """Read from thesis figs. 5.16 (load capacity 10) and 5.17 (k_xy = 0)."""

    def at(eccentricity):
        return characteristics(bearing, [eccentricity], 0.5)

    assert brentq(lambda e: at(e).load[0] - 10, 0.1, 0.97) == pytest.approx(
        load, abs=0.01
    )
    assert brentq(
        lambda e: at(e).stiffness[0, 0, 1], 0.1, 0.97
    ) == pytest.approx(sign_change, abs=0.01)


def test_galerkin_bearing_equals_finite_differences_of_van_de_vrande():
    """The solid curves of figs. 4.7 to 4.9, van de Vrande (2001)."""
    result = characteristics('galerkin', [0.1, 0.3, 0.5, 0.7, 0.9], 0.5)
    np.testing.assert_allclose(
        [
            result.load,
            *result.stiffness.reshape(-1, 4).T,
            *result.damping.reshape(-1, 4).T,
        ],
        [
            [0.114, 0.379, 0.795, 1.76, 7.02],
            [0.202, 0.676, 1.46, 3.37, 15.2],
            [1.12, 1.12, 1.05, 0.453, -10.2],
            [-1.16, -1.51, -2.55, -6.26, -42.2],
            [0.103, 0.417, 1.29, 5.24, 70.5],
            [2.27, 2.54, 3.20, 4.88, 11.9],
            [-0.203, -0.704, -1.61, -4.08, -19.9],
            [-0.335, -1.14, -2.53, -6.07, -27.4],
            [2.31, 2.93, 4.83, 11.6, 76.3],
        ],
        # His finite differences (200 x 16 intervals) and the rounding here.
        rtol=0.01,
    )


def test_force_points_upwards_in_the_steady_state():
    result = characteristics('short', [0.5], 0.5)
    # The attitude angle of the short bearing (eq:short-bearing-load).
    x, y = result.position[0]
    assert x / -y == pytest.approx(np.pi / 4 * np.sqrt(1 - 0.5**2) / 0.5)
