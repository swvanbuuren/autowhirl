"""The theory pages against published values and against their own tables.

The sources are listed in
`.claude/skills/documentation/theory-sources.md`.
"""

import itertools
import math
from pathlib import Path

import numpy as np
import pytest
import theory

PAGES = Path(__file__).parents[1] / 'docs' / 'theory'


def page_table(page: str, corner: str) -> np.ndarray:
    """Return the numbers in the rows of the table with this corner cell."""
    lines = (PAGES / page).read_text(encoding='utf-8').splitlines()
    start = next(
        i for i, line in enumerate(lines) if line.startswith(f'| {corner} |')
    )
    rows = itertools.takewhile(lambda line: line[:1] == '|', lines[start + 2 :])
    return np.array(
        [[float(cell) for cell in row.strip('| ').split('|')] for row in rows]
    )


def test_force_equals_impedance_of_childs():
    """Childs et al. (1977), eqs. 14 and 15 in the scaling of the pages."""
    along, across = np.array([0.6, -0.8]), np.array([0.8, 0.6])
    alpha, size, speed, kappa = 2.2, 0.7, 1.7, 0.8
    squeeze = size * (math.cos(alpha) * along - math.sin(alpha) * across)
    position = 0.5 * along
    velocity = squeeze + speed / 2 * 0.5 * across
    w_along, w_across = theory.childs_impedance(0.5, alpha, 1 / (2 * kappa))

    # Rounding only: the integrand is smooth.
    np.testing.assert_allclose(
        theory.force(position, velocity, speed, kappa),
        -size * (w_along * along + w_across * across),
        rtol=1e-12,
    )


def test_force_derivatives_equal_central_differences():
    state = np.array([0.3, -0.5, 0.2, 0.4, 1.7])

    def force(x):
        return theory.force(x[:2], x[2:4], x[4], 0.8)

    step = 1e-5
    differences = np.column_stack(
        [
            (force(state + step * unit) - force(state - step * unit))
            / (2 * step)
            for unit in np.eye(5)
        ]
    )
    derivatives = np.column_stack(
        theory.force_derivatives(state[:2], state[2:4], state[4], 0.8)
    )
    # Truncation and rounding of the differences are both near 1e-9.
    np.testing.assert_allclose(derivatives, differences, rtol=1e-7)


def test_series_continues_recurrence():
    # s = 0.1, where the evaluation switches; rounding grows as 1e-16 / s^3.
    n, t = 0.9, math.sqrt(1 - 0.9**2 * 1.1)
    np.testing.assert_allclose(
        theory.series(n, t), theory.recurrence(n, t), rtol=1e-11
    )


def test_page_lists_calculated_hopf_points():
    rows = page_table('rotors/symmetric.md', r'\(F_0^*\)')
    expected = [
        (speed, eccentricity, whirl / speed)
        for speed, eccentricity, whirl in map(theory.hopf, rows[:, 0])
    ]
    # Half a unit in the last digit that the page prints.
    np.testing.assert_allclose(
        rows[:, 1:3], np.array(expected)[:, :2], atol=6e-6
    )
    np.testing.assert_allclose(rows[:, 3], np.array(expected)[:, 2], atol=6e-5)


@pytest.mark.parametrize(
    ('load', 'speed'), [(0.5, 2.7563), (1, 2.7353), (2, 2.6712)]
)
def test_hopf_speed_equals_van_de_vrande(load, speed):
    """Van de Vrande (2001), sec. 5.2, pp. 60 and 61."""
    assert theory.hopf(load)[0] == pytest.approx(speed, abs=1e-4)


def test_heavily_loaded_equilibrium_is_always_stable():
    """San Andres (2010), Notes 5: stable for eccentricity ratios > 0.75."""
    assert theory.hopf(1e4)[1] == pytest.approx(0.756, abs=5e-4)


def test_bifurcation_changes_type_at_load_on_page():
    assert theory.lyapunov(1.25, theory.force) > 0
    assert theory.lyapunov(1.27, theory.force) < 0


def test_fixed_film_changes_type_as_van_breemen():
    """Van Breemen (2016), fig. 4.2: at 0.59, which is 2 / load here."""
    assert theory.lyapunov(2 / 0.595, theory.fixed_film_force) > 0
    assert theory.lyapunov(2 / 0.585, theory.fixed_film_force) < 0


def test_page_lists_calculated_error_of_short_bearing():
    rows = page_table('bearings/short.md', r'\(L/D\)')
    for slenderness, *ratios in rows:
        expected = [
            math.hypot(
                *theory.force(
                    np.array([0, -e]), np.zeros(2), 1.0, 1 / (2 * slenderness)
                )
            )
            / theory.finite_bearing_load(e, slenderness)
            for e in (0.1, 0.3, 0.5, 0.7, 0.9)
        ]
        # Discretization error of the finite bearing at large eccentricity.
        np.testing.assert_allclose(ratios, expected, rtol=0.01)


@pytest.mark.parametrize(
    ('slenderness', 'least', 'most'), [(0.5, 0.01, 0.15), (1, 0.07, 0.17)]
)
def test_guembel_load_is_below_reynolds_as_on_page(slenderness, least, most):
    deficits = [
        1
        - theory.finite_bearing_load(e, slenderness)
        / theory.finite_bearing_load(e, slenderness, reynolds=True)
        for e in (0.1, 0.9)
    ]
    assert deficits == pytest.approx([least, most], abs=0.005)
