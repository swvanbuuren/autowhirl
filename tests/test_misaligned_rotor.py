"""The misaligned rotor, from C++ to the studies."""

import csv
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np
import pytest
import theory
import tilted

from autowhirl.plotting import case_figures, equilibria, overviews
from autowhirl.study import (
    Study,
    calculate,
    find_hopf_points,
    read_result,
)

ROOT = Path(__file__).parents[1]
STUDY = Study.read(ROOT / 'studies' / 'mis-short.toml')
# Whirl of both modes, only a cylindrical motion, and a mixed one.
CASES = [(1, 0, 0), (0.5, 0.3, 0), (0.5, 0.3, 90)]


def reference_2014():
    """Return the bifurcations of 2014, by load and unbalance.

    Each has a type, a speed and the largest eccentricity in x. The unbalance
    has the phase 0: for other phases the code of 2014 was wrong. Points with an
    eccentricity above 0.99 are left out.
    """
    file = ROOT / 'tests' / 'reference' / 'misaligned_2014.csv'
    points = {}
    with file.open(encoding='utf-8', newline='') as rows:
        for row in csv.DictReader(rows):
            case = (float(row['load']), float(row['unbalance']))
            points.setdefault(case, []).append(
                (row['type'], float(row['speed']), float(row['eccentricity_x']))
            )
    return points


def missing(expected, result):
    """Return the expected bifurcations that were not found within 0.1 %."""
    found = [
        (
            point.type,
            point.values['speed'],
            abs(point.values['MAX U(1)' if run.branch.periodic else 'U(1)']),
        )
        for run in result.runs
        for point in run.points('HB', 'PD', 'TR', 'LP')
    ]
    return [
        (kind, *values)
        for kind, *values in expected
        if not any(
            kind == other and np.allclose(values, others, rtol=1e-3, atol=0)
            for other, *others in found
        )
    ]


def calculate_all(cases, directory):
    """Calculate cases in parallel and return their results by case."""
    studies = [
        STUDY.updated(loads=(f,), unbalances=(a,), phases=(phase,))
        for f, a, phase in cases
    ]
    with ProcessPoolExecutor(4) as pool:
        futures = [
            pool.submit(calculate, study, case, directory / case.name)
            for study in studies
            for case in study.cases()
        ]
        return {
            case: future.result()
            for case, future in zip(cases, futures, strict=True)
        }


@pytest.fixture(scope='module')
def directory(tmp_path_factory):
    return tmp_path_factory.mktemp('study')


@pytest.fixture(scope='module')
def results(directory):
    return calculate_all(CASES, directory)


@pytest.mark.parametrize('case', CASES[:2])
def test_bifurcations_match_2014(results, case):
    expected = reference_2014()[case[:2]]
    assert expected
    assert missing(expected, results[case]) == []


@pytest.mark.sweep
def test_all_cases_match_2014(tmp_path):
    expected = reference_2014()
    results = calculate_all([(*case, 0) for case in expected], tmp_path)
    assert {
        (load, unbalance): lost
        for (load, unbalance, _), result in results.items()
        if (lost := missing(expected[load, unbalance], result))
    } == {
        # A fold behind a point where another branch crosses.
        (1, 0.1): [('LP', 18.544092, 0.75708251)]
    }


@pytest.mark.sweep
def test_opposite_unbalances_give_unequal_journals(tmp_path):
    """AUTO turns back at the branch point in the first attempt."""
    study = STUDY.updated(
        loads=(2,), unbalances=(0.3,), phases=(180,), contact={}
    )
    rotation, other = calculate(study, study.cases()[0], tmp_path).runs
    for run in (rotation, other):
        assert run.branch['speed'][-1] == pytest.approx(study.last_speed)
    paths = [
        [run.branch[f'eccentricity{journal}'][-1] for journal in (1, 2)]
        for run in (rotation, other)
    ]
    assert paths[0][0] == pytest.approx(paths[0][1], rel=1e-6)
    assert abs(paths[1][0] - paths[1][1]) > 0.1


@pytest.mark.sweep
def test_step_onto_the_unit_circle_hides_no_bifurcation(tmp_path):
    """AUTO misses the torus bifurcation in the first attempt.

    Half the step meets the same point of the branch again.
    """
    study = Study.read(ROOT / 'studies' / 'mis-long.toml').updated(
        loads=(0.5,), unbalances=(0.3,), phases=(22.5,), doublings=0, contact={}
    )
    (rotation,) = calculate(study, study.cases()[0], tmp_path).runs
    assert len(rotation.points('TR')) == 1
    assert not rotation.misses_bifurcation()


def test_each_mode_begins_to_whirl_at_its_own_hopf_point(results):
    result = results[1, 0, 0]
    partials = partial(theory.short_partials, kappa=0.5)
    tilt = theory.tilt_parameters(span=10, length=12, kappa=0.5)
    points = result.runs[0].points('HB')
    # The tolerances of AUTO and the 11 digits of its file.
    assert [p.values['speed'] for p in points] == pytest.approx(
        [
            theory.rotor_hopf(1, partials, 1.0, 6.0)[0],
            theory.rotor_hopf(1, partials, 1.0, 6.0, tilt)[0],
        ],
        rel=1e-7,
    )
    assert [result.hopf_mode(p) for p in points] == ['cylindrical', 'conical']
    # The cylindrical whirl stays pure; the conical one is pure at its start.
    cylindrical, conical = (r.branch['conical_share'] for r in result.runs[1:])
    np.testing.assert_allclose(cylindrical[1:], 0, atol=1e-9)
    assert conical[1] == pytest.approx(1, abs=1e-6)


def test_conical_whirl_begins_at_hopf_point_of_tilted_film(tmp_path):
    study = Study.read(ROOT / 'studies' / 'mis-galerkin.toml').updated(
        loads=(0.5,), unbalances=(0,), tilted_film=True
    )
    result = find_hopf_points(study, study.cases()[0], tmp_path)
    (conical,) = (
        point
        for point in result.runs[0].points('HB')
        if result.hopf_mode(point) == 'conical'
    )
    # The size of the C++ model.
    partials = partial(
        tilted.conical_partials, kappa=0.5, span=10, size=tilted.Size(16, 8, 8)
    )
    tilt = theory.tilt_parameters(span=10, length=12, kappa=0.5)
    # The tolerances of AUTO and the 11 digits of its file.
    assert conical.values['speed'] == pytest.approx(
        theory.rotor_hopf(0.5, partials, 1.0, 6.5, tilt)[0], rel=1e-7
    )


def test_measures_are_those_of_the_stored_motion(results):
    run = results[0.5, 0.3, 90].runs[0]
    point = run.points('UZ')[-1]
    solution = run.solution(point)
    first, second = solution.states[:, :4], solution.states[:, 4:8]

    def mean_square(state):
        speed = np.hypot(state[:, 1], state[:, 3])
        return np.trapezoid(speed**2, solution.time)

    share = mean_square(first - second) / (
        2 * (mean_square(first) + mean_square(second))
    )
    assert 0.1 < share < 0.9
    # The error of the trapezoidal rule with 320 points.
    assert point.values['conical_share'] == pytest.approx(share, rel=1e-4)
    for name, state in (('eccentricity1', first), ('eccentricity2', second)):
        largest = np.hypot(state[:, 0], state[:, 2]).max()
        assert point.values[name] == pytest.approx(largest, rel=1e-9)


def test_stored_results_give_the_default_plots(results, directory):
    stored = [read_result(d) for d in sorted(directory.iterdir())]
    assert len(stored) == len(results)
    for result in stored:
        figures = case_figures(result)
        assert set(figures) == {'diagram', 'orbits', 'multipliers'}
        # A panel for each bearing and one for the mode, below two legends.
        assert len(figures['diagram'].ci.items) == 5
    assert set(overviews(stored)) == {'overview_load=0.5', 'overview_load=1'}
    assert equilibria([r for r in stored if r.case.unbalance == 0]).ci.items


def test_balanced_rotor_has_one_case_for_all_phases():
    cases = STUDY.updated(loads=(1,), unbalances=(0, 0.1)).cases()
    assert len({case.name for case in cases}) == len(cases) == 6
