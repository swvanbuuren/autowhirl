"""The theory pages against published values and against their own tables.

The sources are listed in
`.claude/skills/documentation/theory-sources.md`.
"""

import itertools
import math
from functools import partial
from pathlib import Path

import numpy as np
import pytest
import theory
from scipy.optimize import brentq

PAGES = Path(__file__).parents[1] / 'docs' / 'theory'


def page_table(page: str, corner: str) -> np.ndarray:
    """Return the numbers in the rows of the table with this corner cell."""
    lines = (PAGES / page).read_text(encoding='utf-8').splitlines()
    start = next(
        i for i, line in enumerate(lines) if line.startswith(f'| {corner} |')
    )
    rows = itertools.takewhile(lambda line: line[:1] == '|', lines[start + 2 :])
    return np.array(
        [
            [float(cell.strip() or 'nan') for cell in row.strip('|').split('|')]
            for row in rows
        ]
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


def test_heavily_loaded_galerkin_bearing_is_always_stable_as_on_page():
    galerkin = partial(theory.galerkin_partials, kappa=0.5)
    eccentricity = theory.rotor_hopf(1e3, galerkin, 1.0, 1e3)[1]
    assert eccentricity == pytest.approx(0.823, abs=5e-4)


def test_bifurcation_changes_type_at_load_on_page():
    assert theory.lyapunov(1.25, theory.force) > 0
    assert theory.lyapunov(1.27, theory.force) < 0


def test_fixed_film_changes_type_as_van_breemen():
    """Van Breemen (2016), fig. 4.2: at 0.59, which is 2 / load here."""
    assert theory.lyapunov(2 / 0.595, theory.fixed_film_force) > 0
    assert theory.lyapunov(2 / 0.585, theory.fixed_film_force) < 0


def short(position, squeeze, kappa):
    return theory.short_partials(position, squeeze, kappa)


def long(position, squeeze, _kappa):
    return theory.long_partials(position, squeeze)


@pytest.mark.parametrize(
    ('page', 'bearing'),
    [('short', short), ('long', long), ('hybrid', theory.hybrid_partials)],
)
def test_page_lists_calculated_error_of_bearing(page, bearing):
    rows = page_table(f'bearings/{page}.md', r'\(L/D\)')
    for slenderness, *ratios in rows:
        expected = [
            math.hypot(
                *bearing(
                    np.array([0, -e]), np.array([-e / 2, 0]), 0.5 / slenderness
                )[0]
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


def differences(function, point):
    """Return the central differences, as columns."""
    step = 1e-5
    return np.column_stack(
        [
            (function(point + step * unit) - function(point - step * unit))
            / (2 * step)
            for unit in np.eye(point.size)
        ]
    )


@pytest.mark.parametrize(
    'bearing', [long, theory.hybrid_partials, theory.galerkin_partials]
)
def test_partials_equal_central_differences(bearing):
    state = np.array([0.3, -0.5, 0.2, 0.7])
    _, by_position, by_squeeze = bearing(state[:2], state[2:], 0.5)
    np.testing.assert_allclose(
        np.hstack((by_position, by_squeeze)),
        differences(lambda x: bearing(x[:2], x[2:], 0.5)[0], state),
        rtol=1e-7,
    )


def test_long_force_is_integral_of_pressure():
    position, squeeze = np.array([0.3, -0.5]), np.array([0.2, 0.7])
    along = position / math.hypot(*position)
    theta = np.linspace(0, 2 * math.pi, 20000, endpoint=False)
    m = np.outer(np.cos(theta), along) + np.outer(
        np.sin(theta), theory.ROTATE @ along
    )
    pressure = theory.long_pressure(position, squeeze, 0.0, theta)
    # The kinks where the pressure becomes zero limit the trapezoidal rule.
    np.testing.assert_allclose(
        3 * 2 * math.pi / theta.size * np.maximum(pressure, 0) @ m,
        theory.long_partials(position, squeeze)[0],
        rtol=1e-6,
    )


def test_long_pressure_equals_figure_of_thesis():
    """Thesis fig. 4.2b: maximum 6.9 near 3.3 rad for this state."""
    theta = np.linspace(0, 2 * math.pi, 2001)
    pressure = theory.long_pressure(
        np.array([0.5, -0.5]), np.array([0.9, 0.3]), 1.0, theta
    )
    assert pressure.max() == pytest.approx(6.9, abs=0.1)
    assert theta[pressure.argmax()] == pytest.approx(3.3, abs=0.05)


def test_long_series_continues_closed_form():
    n, t = 0.9, math.sqrt(1 - 0.9**2 * 1.1)
    np.testing.assert_allclose(
        theory.long_series(n, t), theory.long_recurrence(n, t), rtol=1e-11
    )


def test_long_steady_state_equals_van_de_vrande():
    """Van de Vrande (2001), p. 45: Sommerfeld number and attitude angle."""
    e = 0.6
    across, along = theory.long_partials(
        np.array([0, -e]), np.array([-e / 2, 0])
    )[0]
    root = math.sqrt(4 * e**2 + math.pi**2 * (1 - e**2))
    load = 3 * e * root / ((2 + e**2) * (1 - e**2))
    assert math.hypot(across, along) == pytest.approx(load, rel=1e-12)
    assert across / along == pytest.approx(
        math.pi * math.sqrt(1 - e**2) / (2 * e), rel=1e-12
    )


@pytest.mark.parametrize(('index', 'bearing'), [(0, short), (1, long)])
def test_mean_of_opposite_velocities_is_value_at_rest(index, bearing):
    position, squeeze = np.array([0.3, -0.5]), np.array([0.2, 0.7])
    mean = (
        bearing(position, squeeze, 0.5)[2] + bearing(position, -squeeze, 0.5)[2]
    )
    np.testing.assert_allclose(
        -mean / 2, theory.mean_impedances(position, 0.5)[index], rtol=1e-12
    )


@pytest.mark.parametrize(('alpha', 'error'), [(1, 0.12), (179, 1.3)])
def test_gross_condition_differs_from_open_ends_as_on_page(alpha, error):
    theta = np.linspace(0, 2 * math.pi, 4000, endpoint=False)
    h3 = (1 + 0.5 * np.cos(theta)) ** 3
    angle = math.radians(alpha)
    pressure = theory.long_pressure(
        np.array([0.5, 0]),
        np.array([math.cos(angle), -math.sin(angle)]),
        0.0,
        theta,
    )
    m = np.stack((np.cos(theta), np.sin(theta)))
    gross = m @ np.maximum(pressure, 0)
    open_ends = m @ np.maximum(pressure - h3 @ pressure / h3.sum(), 0)
    assert math.hypot(*(gross - open_ends)) / math.hypot(
        *open_ends
    ) == pytest.approx(error, rel=0.05)


def test_page_lists_calculated_error_of_moving_hybrid_bearing():
    rows = page_table('bearings/hybrid.md', r'\(\alpha\)')
    for degrees, *errors in rows:
        alpha = math.radians(degrees)
        squeeze = np.array([math.cos(alpha), -math.sin(alpha)])
        for e, error in zip((0.1, 0.5, 0.8), errors, strict=True):
            exact = theory.finite_bearing_force(e, alpha, 1)
            hybrid = theory.hybrid_partials(np.array([e, 0]), squeeze, 0.5)[0]
            assert math.hypot(*(hybrid - exact)) / math.hypot(
                *exact
            ) == pytest.approx(error, abs=0.01)


def test_components_along_squeeze_velocity_have_equal_signs():
    for e in np.linspace(0.02, 0.98, 25):
        for alpha in np.linspace(0.02, math.pi - 0.02, 60):
            cos, sin = math.cos(alpha), math.sin(alpha)
            frame = np.array([[cos, -sin], [sin, cos]])
            for w in theory.eccentricity_components(e, alpha, 0.5):
                assert (frame @ w > 0).all()


def test_page_lists_error_of_hybrid_bearing_in_both_frames():
    def errors(e, degrees):
        """Return the error in the frame here and in that of eq. 4.17."""
        alpha = math.radians(degrees)
        position = np.array([e, 0])
        squeeze = np.array([math.cos(alpha), -math.sin(alpha)])
        exact = theory.galerkin_partials(position, squeeze, 0.5)[0]
        return [
            math.hypot(*(force - exact)) / math.hypot(*exact)
            for force in (
                theory.hybrid_partials(position, squeeze, 0.5)[0],
                theory.van_de_vrande_force(position, squeeze, 0.5),
            )
        ]

    for e, pole, *at_135, largest in page_table(
        'bearings/hybrid.md', r'Inward motion, \(\varepsilon\)'
    ):

        def denominator(degrees, e=e):
            parts = theory.eccentricity_components(
                e, math.radians(degrees), 0.5
            )
            return sum(part[0] for part in parts)

        assert pole == pytest.approx(brentq(denominator, 91, 179), abs=0.05)
        assert at_135 == pytest.approx(errors(e, 135), abs=0.005)
        assert largest == pytest.approx(
            max(errors(e, degrees)[0] for degrees in range(1, 180, 5)),
            abs=0.005,
        )


def test_page_lists_error_of_damping_in_both_frames():
    for e, *listed in page_table(
        'bearings/hybrid.md', r'At rest, \(\varepsilon\)'
    ):
        position = np.array([0, -e])
        squeeze = -theory.ROTATE @ position / 2
        ours, other, exact = (
            bearing(position, squeeze, 0.5)[2]
            for bearing in (
                theory.hybrid_partials,
                theory.van_de_vrande_partials,
                theory.galerkin_partials,
            )
        )
        expected = [
            np.linalg.norm(damping - exact) / np.linalg.norm(exact)
            for damping in (ours, other)
        ]
        assert listed == pytest.approx(expected, abs=0.0005)


def test_page_lists_hopf_speeds_in_both_frames():
    for load, *speeds in page_table('bearings/hybrid.md', r'Load \(F_0^*\)'):
        expected = [
            theory.rotor_hopf(
                load, lambda x, v, b=bearing: b(x, v, 0.5), 1.0, 6 + load
            )[0]
            for bearing in (
                theory.hybrid_partials,
                theory.van_de_vrande_partials,
                theory.galerkin_partials,
            )
        ]
        assert speeds == pytest.approx(expected, abs=6e-4)


def test_page_lists_calculated_hopf_points_of_other_bearings():
    rows = page_table('rotors/symmetric.md', r'Load \(F_0^*\)')
    for load, *values in rows:
        expected = [
            (speed, whirl / speed)
            for bearing in (
                long,
                theory.hybrid_partials,
                theory.galerkin_partials,
            )
            for speed, _, whirl in [
                theory.rotor_hopf(
                    load, lambda x, v, b=bearing: b(x, v, 0.5), 1.0, 6 + load
                )
            ]
        ]
        # Half a unit in the last digit that the page prints.
        np.testing.assert_allclose(
            np.reshape(values, (3, 2)) - expected,
            np.zeros((3, 2)),
            atol=6e-5,
        )


def test_page_lists_calculated_conical_hopf_points():
    tilt = theory.tilt_parameters(span=10, length=12, kappa=0.5)
    for load, *values in page_table(
        'rotors/misaligned.md', r'Conical, \(F_0^*\)'
    ):
        expected = [
            (speed, whirl / speed)
            for bearing in (
                partial(theory.short_partials, kappa=0.5),
                theory.long_partials,
                partial(theory.hybrid_partials, kappa=0.5),
                partial(theory.galerkin_partials, kappa=0.5),
            )
            for speed, _, whirl in [
                theory.rotor_hopf(load, bearing, 1.0, 6 + load, tilt)
            ]
        ]
        difference = np.reshape(values, (4, 2)) - expected
        # Half a unit in the last digit that the page prints.
        assert np.abs(difference[:, 0]).max() < 6e-6
        assert np.abs(difference[:, 1]).max() < 6e-5


# His Sommerfeld number is 1 / (4 kappa^2 F_0^*). The bearings lie at 0.3 and
# 0.7 of the length, which is 20 times the radius.
@pytest.mark.parametrize(
    ('sommerfeld', 'conical', 'cylindrical'),
    [(1, 1.90, 2.74), (10, 1.94, 2.76)],
)
def test_overhung_rotor_is_first_unstable_in_the_conical_motion(
    sommerfeld, conical, cylindrical
):
    """Boyaci (2011), fig. 5.6, read as 1.9 and 2.75."""
    short = partial(theory.short_partials, kappa=0.5)
    tilt = theory.tilt_parameters(span=4, length=10, kappa=0.5)
    speeds = [
        theory.rotor_hopf(1 / sommerfeld, short, 1.0, 6.0, t)[0]
        for t in (tilt, (1.0, 0.0))
    ]
    # Half a unit in the last digit that the page prints.
    assert speeds == pytest.approx([conical, cylindrical], abs=6e-3)


def test_page_lists_calculated_error_of_contact_fit():
    for distance, *ratios in page_table('bearings/contact.md', r'\(d\)'):
        expected = [
            theory.height_fit(distance, power)
            / theory.height_integral(distance, power)
            for power in (1.5, 2.5)
        ]
        np.testing.assert_allclose(ratios, expected, atol=6e-3)


def test_page_lists_calculated_contact_force():
    rows = page_table('bearings/contact.md', r'\(\varepsilon\)')
    expected = [
        math.hypot(*theory.contact_force(np.array([e, 0]), 30, 50))
        for e in rows[:, 0]
    ]
    np.testing.assert_allclose(rows[:, 1], expected, rtol=0.08, atol=6e-4)


def test_contact_force_is_integral_of_pressure():
    theta = np.linspace(0, 2 * math.pi, 2000, endpoint=False)
    pressure = [
        theory.height_fit(50 * (1 + 0.97 * math.cos(a)), 1.5) for a in theta
    ]
    integral = 3 * 2 * math.pi / theta.size * np.cos(theta) @ pressure
    np.testing.assert_allclose(
        theory.contact_force(np.array([0.97, 0]), 1, 50),
        [integral, 0],
        rtol=1e-9,
    )


@pytest.mark.parametrize(('clearance', 'error'), [(200, 1e-6), (500, 1e-4)])
@pytest.mark.parametrize('power', [1.5, 2.5])
def test_contact_quadrature_has_error_on_page(clearance, error, power):
    def forces(points):
        return np.array(
            [
                theory.contact_force(
                    np.array([e, 0]), 1, clearance, power, points
                )[0]
                for e in np.linspace(0.5, 1, 51)
            ]
        )

    exact = forces(4000)
    relevant = exact < 1e-6 * exact[-1]
    np.testing.assert_allclose(
        forces(64)[relevant], exact[relevant], rtol=error
    )


# Harmonics and axial functions, and the load for Omega* = 1 and L/D = 1.
@pytest.mark.parametrize(
    ('size', 'load'),
    [
        ((5, 4), 11.1152),
        ((9, 5), 11.4147),
        ((14, 10), 11.4212),
        ((24, 15), 11.4216),
    ],
)
def test_thesis_ansatz_gives_loads_of_thesis(size, load):
    """Thesis table 5.1."""
    position, velocity = np.array([0.5, -0.5]), np.array([0.9, 0.3])
    v = velocity - theory.ROTATE @ position / 2
    alpha = math.atan2(v[1], v[0]) - math.atan2(*position[::-1])
    force = theory.thesis_force(math.hypot(*position), alpha, 0.5, size)
    # The thesis has up to 1.5 units in the last digit less.
    assert math.hypot(*v) * math.hypot(*force) == pytest.approx(load, abs=2e-4)


def test_galerkin_gives_load_of_thesis_table():
    """The row of autowhirl in docs/improvements.md, "Calculation speed"."""
    position, velocity = np.array([0.5, -0.5]), np.array([0.9, 0.3])
    squeeze = velocity - theory.ROTATE @ position / 2
    force = theory.galerkin_force(position, squeeze, 0.5)
    assert math.hypot(*force) == pytest.approx(11.4219, abs=5e-5)


def test_both_ansatzes_converge_to_same_force():
    states = [(0.5, 1.0), (0.8, 2.2), (0.9, math.pi / 2)]
    np.testing.assert_allclose(
        [theory.thesis_force(*state, 0.5, (70, 40)) for state in states],
        [galerkin(*state, 0.5, (70, 8)) for state in states],
        # The cosines converge with 1 / M^3.
        rtol=1e-5,
    )


def test_galerkin_force_equals_finite_differences():
    states = [(0.3, 0.5), (0.5, 1.0), (0.5, 2.5)]
    np.testing.assert_allclose(
        [theory.finite_bearing_force(*state, 1) for state in states],
        [galerkin(*state, 0.5) * [1, -1] for state in states],
        # Discretization error of the finite differences.
        rtol=0.01,
    )


def galerkin(eccentricity, alpha, kappa, size=theory.SIZE):
    """Return the force along and across the eccentricity for speed 1."""
    return theory.galerkin_matrix(eccentricity, alpha, kappa, size) @ [
        math.cos(alpha),
        math.sin(alpha),
    ]


def largest_error(eccentricities, degrees, kappa, size):
    """Return the largest error relative to a converged solution."""
    errors = []
    for e, alpha in itertools.product(eccentricities, np.radians(degrees)):
        exact = galerkin(e, alpha, kappa, (70, 8))
        difference = galerkin(e, alpha, kappa, size) - exact
        errors.append(math.hypot(*difference) / math.hypot(*exact))
    return max(errors)


APPROACH, LEAVE = (1, 30, 60, 90), (120, 135, 150, 165, 179)


@pytest.mark.parametrize(
    ('corner', 'degrees'), [('Approach', APPROACH), ('Leaving', LEAVE)]
)
def test_page_lists_error_for_number_of_harmonics(corner, degrees):
    for e, *errors in page_table(
        'bearings/galerkin.md', rf'{corner}, \(\varepsilon\)'
    ):
        expected = [
            largest_error([e], degrees, 0.5, (n, 8))
            for n in (12, 16, 20, 24, 32)
        ]
        # The page prints one digit.
        np.testing.assert_allclose(errors, expected, rtol=0.35)


def test_page_lists_error_for_number_of_axial_functions():
    for slenderness, *errors in page_table(
        'bearings/galerkin.md', r'Size, \(L/D\)'
    ):
        expected = [
            largest_error(
                (0.1, 0.5, 0.9), APPROACH + LEAVE, 0.5 / slenderness, (70, m)
            )
            for m in (1, 2, 3, 4)
        ]
        np.testing.assert_allclose(errors, expected, rtol=0.35)


def test_page_lists_axial_functions():
    table = page_table('bearings/galerkin.md', r'\(m\)')
    sizes = np.array([1, 2, 3])
    values = [theory.axial_eigenvalues(int(size)) for size in sizes]
    np.testing.assert_allclose(np.ravel(values[0]), [10, 5 / 6])
    np.testing.assert_allclose(table[:2, [1, 3]].T, values[1], atol=6e-7)
    np.testing.assert_allclose(table[:, [2, 4]].T, values[2], atol=6e-7)
    np.testing.assert_allclose(
        [weights.sum() for _, weights in values],
        1 - 1 / ((sizes + 1) * (2 * sizes + 1)),
    )


def test_boundaries_converge_as_on_page():
    ranges = [
        theory.boundary_steps(e, math.radians(degrees), kappa, theory.SIZE)
        for e in (0.1, 0.5, 0.8, 0.9, 0.95)
        for kappa in (0.25, 0.5, 2)
        for degrees in (1, 45, 90, 120, 130, 150, 165, 179)
    ]
    errors = [
        np.abs(np.angle(np.exp(1j * (steps - exact))))
        for exact, steps in ranges
    ]
    assert (np.max(errors, axis=(0, 2)) < [0.4, 2e-2, 2e-5, 6e-14]).all()


def test_page_lists_steps_to_boundaries():
    _, steps = theory.boundary_steps(
        0.8, math.atan2(-0.8, 0.6), 0.5, theory.SIZE
    )
    table = page_table('bearings/galerkin.md', 'Steps')
    np.testing.assert_allclose(
        table[:, 1:], np.degrees(steps) % 360, rtol=0, atol=6e-5
    )


def test_mean_pressure_has_two_zeros_as_on_page():
    limits = ((0.25, 0.99), (0.5, 0.995), (2, 0.995))
    for (kappa, e), degrees in itertools.product(limits, range(5, 180, 5)):
        # Raises an error for any other number.
        theory.galerkin_matrix(e, math.radians(degrees), kappa)


@pytest.mark.parametrize(
    ('degrees', 'limit'), [((30, 60, 90), 5e-5), ((120, 150, 179), 2e-3)]
)
def test_common_boundaries_change_force_as_little_as_on_page(degrees, limit):
    for e, kappa, alpha in itertools.product(
        (0.5, 0.95), (0.25, 0.5), np.radians(degrees)
    ):
        common = theory.thesis_force(e, alpha, kappa, (60, 8))
        separate = theory.thesis_force(e, alpha, kappa, (60, 8), sections=12)
        assert math.hypot(*(common - separate)) < limit * math.hypot(*separate)


def test_centered_galerkin_bearing_has_damping_of_van_de_vrande():
    damping = -galerkin(1e-9, 0.0, 0.5)[0]
    assert damping == pytest.approx(2.247, abs=5e-4)
    assert damping == pytest.approx(3 * math.pi * (1 - math.tanh(1)))


def test_page_lists_effect_of_tilt_within_bearing():
    span = 10
    for e, *changes in page_table(
        'rotors/misaligned.md', r'Bearing 1, \(\varepsilon\)'
    ):
        aligned = theory.tilted_force(e, 0)[0]
        expected = [
            math.hypot(*(force + 2 / span * moment - aligned))
            / math.hypot(*aligned)
            for delta in (0.1, e)
            for force, moment in [theory.tilted_force(e, 2 * delta / span)]
        ]
        # Half a unit in the last digit that the page prints, and 2% from the
        # discretization close to the wall.
        assert changes == pytest.approx(expected, rel=0.03, abs=6e-5)
