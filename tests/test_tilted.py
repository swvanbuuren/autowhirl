"""The theory of tilted journals against finite differences and the thesis."""

import math
from functools import partial

import numpy as np
import pytest
import theory
import tilted
from test_theory import page_table
from tilted import FOUR_ZEROS, OBLIQUE, SHIFTED, Motion, Size

PAGE = 'bearings/galerkin-tilted.md'


def test_state_with_four_zeros_has_them():
    size = Size(16, 8, 8)
    solution = tilted.solve(FOUR_ZEROS, 0.5, size)
    _, series = tilted.in_sections(solution.coefficients, size)
    ranges = [len(tilted.positive_ranges(*s)) for s in series]
    assert ranges == [1, 1, 1, 1, 1, 1, 2, 2]


def test_boundaries_close_to_a_double_zero():
    # The series cos(x - a) - cos(w) is positive only between a - w and a + w.
    center, half = 10 * 2 * math.pi / tilted.SCAN, 0.005
    [found] = tilted.positive_ranges(
        np.array([-math.cos(half), math.cos(center)]),
        np.array([0, math.sin(center)]),
    )
    # Rounding of the series, divided by its small slope.
    assert found == pytest.approx((center - half, center + half), abs=1e-12)


@pytest.mark.parametrize('motion', [OBLIQUE, FOUR_ZEROS])
def test_force_and_moment_equal_finite_differences(motion):
    expected = tilted.finite_differences(motion, 0.5)
    np.testing.assert_allclose(
        tilted.film_force(motion, 0.5, Size(24, 8, 48)),
        expected,
        # Discretization error of the finite differences.
        atol=2e-3 * np.abs(expected).max(),
    )


@pytest.mark.parametrize('motion', [OBLIQUE, FOUR_ZEROS])
def test_derivatives_equal_central_differences(motion):
    size = Size(16, 6, 8)
    state = np.append(np.concatenate(motion), 0.5)

    def force(x):
        return tilted.film_force(Motion(*x[:8].reshape(4, 2)), x[8], size)

    step = 1e-5
    differences = np.column_stack(
        [
            (force(state + step * unit) - force(state - step * unit))
            / (2 * step)
            for unit in np.eye(9)
        ]
    )
    np.testing.assert_allclose(
        tilted.film_partials(motion, 0.5, size),
        differences,
        # Truncation of the differences.
        atol=1e-7 * np.abs(differences).max(),
    )


def test_journal_without_tilt_has_force_of_aligned_bearing():
    motion = tilted.at_rest(np.array([0.48, -0.64]), np.zeros(2))
    np.testing.assert_allclose(
        # Eight functions contain the four even ones of the aligned bearing.
        tilted.film_force(motion, 0.5, Size(24, 8, 6)),
        [*theory.galerkin_force(motion.position, motion.squeeze, 0.5), 0, 0],
        atol=1e-12,
    )


# The points of N = 50, M = 25, read from the vector graphics.
@pytest.mark.parametrize(
    ('tilt', 'eccentricity', 'force', 'moment'),
    [
        (0.1, 0.8499, 4.4605, 0.2121),
        (0.1, 0.9020, 7.8247, 0.6060),
        (0.5, 0.5500, 1.0583, 0.0885),
        (0.5, 0.7000, 2.3433, 0.3408),
    ],
)
def test_force_and_moment_equal_thesis(tilt, eccentricity, force, moment):
    """Thesis figs. 5.2 and 5.3."""
    motion = tilted.at_rest(np.array([eccentricity, 0]), np.array([tilt, 0]))
    value = tilted.film_force(motion, 0.5, tilted.FINE).reshape(2, 2)
    assert np.hypot(*value.T) == pytest.approx([force, moment], rel=0.01)


def test_page_lists_example_of_boundaries():
    size = Size(16, 8, 8)
    solution = tilted.solve(SHIFTED, 0.5, size)
    _, series = tilted.in_sections(solution.coefficients, size)
    _, steps = tilted.boundary_steps(*series[5])
    rows = [row[1:] for row in page_table(PAGE, 'Step')]
    # Half a unit in the last digit that the page prints.
    np.testing.assert_allclose(rows, np.degrees(steps[:3]), atol=6e-5)


def test_page_lists_error_of_boundaries():
    for tilt, end, *errors in page_table(
        PAGE, r'Boundaries, \(\bar\varepsilon\)'
    ):
        expected = np.max(
            [
                tilted.boundary_errors(motion, 0.5, Size(16, 8, 8))
                for motion in tilted.motions(end, tilt)
            ],
            axis=0,
        )
        # The page prints one digit.
        np.testing.assert_allclose(errors[:2], expected[:2], rtol=0.35)
        # After two steps only rounding remains, about 1e-14. Its digits depend
        # on the processor.
        assert max(*errors[2:], *expected[2:]) < 1e-13


def test_page_lists_finite_force_at_contact():
    toward = np.array([1.0, 0])
    for gap, *values in page_table(PAGE, r'\(\delta\)'):
        expected = []
        for tilt in (0.1, 0.5):
            rest = tilted.at_rest(
                np.array([1 - tilt / 2 - gap, 0]), np.array([tilt, 0])
            )
            approach = rest._replace(squeeze=toward, turn=np.zeros(2))
            expected.append(
                [
                    math.hypot(*tilted.finite_differences(motion, 0.5)[:2])
                    for motion in (rest, approach)
                ]
            )
        # Half a unit in the last digit that the page prints.
        np.testing.assert_allclose(values, np.ravel(expected, 'F'), rtol=5e-3)


def test_page_lists_error_of_contact_in_sections():
    def contact(tilt, count):
        nodes, weights = tilted.sections(count)
        forces = np.array(
            [
                theory.contact_force(
                    np.array([0.995 - tilt / 2 + z * tilt, 0]), 30, 50
                )[0]
                for z in nodes
            ]
        )
        return np.array([weights @ forces, weights * nodes @ forces])

    for tilt, *errors in page_table(PAGE, r'\(\bar\varepsilon\)'):
        exact = contact(tilt, 60)
        expected = [
            np.abs(contact(tilt, k) - exact).max() / abs(exact[0])
            for k in (4, 6, 8, 10)
        ]
        # The page prints one digit.
        np.testing.assert_allclose(errors, expected, rtol=0.35)


@pytest.mark.parametrize('row', range(3))
def test_page_lists_error_for_size(row):
    end, *errors = page_table(PAGE, r'Tilted, \(\varepsilon_\mathrm{e}\)')[row]
    motions = tilted.motions(end, 0.2)
    exact = [
        tilted.film_force(motion, 0.5, Size(44, 14, 16)) for motion in motions
    ]
    sizes = [
        *(Size(32, m, 12) for m in (4, 6, 8)),
        *(Size(n, 12, 12) for n in (12, 16, 24)),
    ]
    expected = [
        max(
            np.abs(tilted.film_force(motion, 0.5, size) - e).max()
            / math.hypot(*e[:2])
            for motion, e in zip(motions, exact, strict=True)
        )
        for size in sizes
    ]
    # The page prints one digit.
    np.testing.assert_allclose(errors, expected, rtol=0.35)


def test_page_lists_effect_of_tilt_on_rotor():
    fine = Size(44, 14, 16)
    for e, *changes in page_table(
        'rotors/misaligned.md', r'Bearing 1, \(\varepsilon\)'
    ):
        position = np.array([e, 0])
        aligned = tilted.film_force(
            tilted.at_rest(position, np.zeros(2)), 0.5, fine
        )[:2]
        expected = [
            math.hypot(*(value[:2] + 0.2 * value[2:] - aligned))
            / math.hypot(*aligned)
            for delta in (0.1, e)
            for value in [
                tilted.film_force(
                    tilted.at_rest(position, np.array([0.2 * delta, 0])),
                    0.5,
                    fine,
                )
            ]
        ]
        # Half a unit in the last digit that the page prints.
        assert changes == pytest.approx(expected, rel=0.03, abs=6e-5)


def test_page_lists_conical_hopf_points_with_tilted_film():
    tilt = theory.tilt_parameters(span=10, length=12, kappa=0.5)
    bearing = partial(
        tilted.conical_partials, kappa=0.5, span=10, size=Size(12, 6, 4)
    )
    for load, *values in page_table(
        'rotors/misaligned.md', r'Tilted film, \(F_0^*\)'
    ):
        speed, _, whirl = theory.rotor_hopf(load, bearing, 1.0, 6 + load, tilt)
        # Half a unit in the last digit that the page prints.
        assert values == pytest.approx([speed, whirl / speed], abs=6e-5)
