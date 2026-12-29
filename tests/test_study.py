"""The studies, compared with 2014, time integration and their own output."""

import logging
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pytest
from reference_2014 import all_cases, bifurcations, load_case, missing
from scipy.integrate import solve_ivp

from autowhirl import _core
from autowhirl.auto import Constants, read_solutions, read_spectra, run
from autowhirl.curves import _closing_line, calculate_map, read_map
from autowhirl.plotting import case_figures, map_figures, overviews
from autowhirl.study import Case, Study, calculate, read_result, same_place

STUDY = Study.read(Path(__file__).parents[1] / 'studies' / 'sym-short.toml')
# Whirl, one pair of period doublings, and a cascade. AUTO misses a period
# doubling of the last one unless the step is reduced.
CASES = [(1.0, 0.0), (2.0, 0.2), (6.0, 0.4), (7.0, 0.1)]


def calculate_all(cases, directory):
    """Calculate cases in parallel and return their results by case."""
    models = [Case(load=f, unbalance=a, kappa=0.5) for f, a in cases]
    with ProcessPoolExecutor(4) as pool:
        futures = [
            pool.submit(calculate, STUDY, case, directory / case.name)
            for case in models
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


@pytest.mark.parametrize('case', CASES)
def test_bifurcations_match_2014(results, case):
    expected = bifurcations(load_case(*case))
    assert expected
    assert missing(expected, bifurcations(results[case].branches)) == []


@pytest.mark.sweep
def test_all_cases_match_2014(tmp_path):
    results = calculate_all(all_cases(), tmp_path)
    assert {
        case: lost
        for case, result in results.items()
        if (
            lost := missing(
                bifurcations(load_case(*case)), bifurcations(result.branches)
            )
        )
    } == {}


def test_eccentricity_is_the_largest_one_of_the_orbit(results):
    (doubled,) = [r for r in results[2.0, 0.2].runs if r.name == 'period-2']
    fold = doubled.points('LP')[-1]
    states = doubled.solution(fold).states
    # AUTO writes both files with 11 digits.
    assert fold.values['eccentricity'] == pytest.approx(
        np.hypot(states[:, 0], states[:, 2]).max(), rel=1e-9
    )


# The period doubling is at speed 2.396.
@pytest.mark.parametrize(('speed', 'stable'), [(2.3, True), (2.5, False)])
def test_multipliers_match_time_integration(
    results, directory, tmp_path, speed, stable
):
    rotation = results[2.0, 0.2].runs[0]
    constants = Constants(
        NDIM=6, IPS=2, ICP=[1, 11], ISP=2, NTST=80, NCOL=4, NMX=100,
        IRS=rotation.points('PD')[0].label, UZSTOP={1: speed},
        EPSL=1e-7, EPSU=1e-7, EPSS=1e-5,
        DS=np.copysign(1e-3, speed - 2.396).item(), DSMIN=1e-7, DSMAX=0.05,
    )  # fmt: skip
    (workdir,) = directory.glob('load=2_*/rotation')
    result = run(
        'sym-short', constants, tmp_path / 'run', start=workdir / 'fort.8'
    )
    orbit = read_solutions(result.solutions_file)[-1]
    multipliers = read_spectra(result.diagnostics_file)[0][-1].values
    parameters, period = orbit.parameters[:4].tolist(), orbit.parameters[10]

    def with_variations(_, state):
        """The motion, and how it changes with its six initial values."""
        u, variation = state[:6], state[6:].reshape(6, 6)
        dfdu, _ = _core.derivatives('sym-short', u, parameters)
        return np.concatenate(
            (_core.rhs('sym-short', u, parameters), (dfdu @ variation).ravel())
        )

    start = np.concatenate((orbit.states[0], np.eye(6).ravel()))
    end = solve_ivp(
        with_variations, (0, period), start, 'DOP853', rtol=1e-9, atol=1e-11
    ).y[:, -1]
    integrated = np.linalg.eigvals(end[6:].reshape(6, 6))

    # The orbits are computed with a tolerance of 1e-7.
    np.testing.assert_allclose(
        np.sort(np.abs(integrated)), np.sort(np.abs(multipliers)), atol=1e-5
    )
    others = np.delete(integrated, np.argmin(np.abs(integrated - 1)))
    assert (np.abs(others).max() < 1) == stable


def test_progress_shows_every_special_point_once(tmp_path, caplog, monkeypatch):
    # Look often enough to see this short run unfinished.
    monkeypatch.setattr('autowhirl.auto.runner._WATCH_INTERVAL', 0.01)
    caplog.set_level(logging.INFO, logger='autowhirl')
    case = Case(load=1, unbalance=0, kappa=0.5)
    result = calculate(STUDY, case, tmp_path / case.name)
    special = [p for b in result.branches for p in b.special_points()]
    ends = [line.split()[-1] for line in caplog.messages]
    assert [end for end in ends if end.isupper()] == [p.type for p in special]


def test_stored_results_give_the_default_plots(results, directory):
    stored = [read_result(d) for d in sorted(directory.iterdir())]
    assert len(stored) == len(results)
    for result in stored:
        assert set(case_figures(result)) == {
            'diagram',
            'orbits',
            'multipliers',
        }
    assert set(overviews(stored)) == {'overview'}


# Without contact this motion ended near the wall at speed 3.2, in 2014 too.
def test_contact_lets_the_branch_of_period_2_return(tmp_path):
    study = STUDY.updated(
        loads=(2,), unbalances=(0.1,), doublings=1, contact={}
    )
    (case,) = study.cases()
    result = calculate(study, case, tmp_path / case.name)
    (doubled,) = [r for r in result.runs if r.name == 'period-2']
    (end,) = doubled.points('BP')
    assert same_place(end, result.runs[0].points('PD')[-1])


@pytest.fixture(scope='module')
def map_directory(tmp_path_factory):
    directory = tmp_path_factory.mktemp('map')
    study = STUDY.updated(unbalances=(0.3, 0.6), last_speed=10)
    with ProcessPoolExecutor(4) as pool:
        calculate_map(study, 2.0, directory, pool)
    return directory


def test_map_joins_the_period_doublings_of_other_unbalances(map_directory):
    curves = read_map(map_directory).curves
    (curve,) = [c for c in curves if c.type == 'PD']
    speed, unbalance = curve.speed, curve.unbalance
    i = np.flatnonzero(np.diff(unbalance > 0.2))
    speeds = speed[i] + (0.2 - unbalance[i]) * (
        np.diff(speed)[i] / np.diff(unbalance)[i]
    )
    expected = [
        speed
        for kind, speed, *_ in bifurcations(load_case(2.0, 0.2))
        if kind == 'PD'
    ]
    # The accuracy that the studies require.
    assert sorted(speeds) == pytest.approx(expected, rel=1e-3)


@pytest.mark.parametrize(
    ('width', 'closes'),
    [
        pytest.param(0.5, True, id='closed-curve'),
        pytest.param(1e-3, False, id='narrow-wedge'),
    ],
)
def test_only_a_closed_curve_ends_at_its_beginning(width, closes):
    """The beginning lies on one side of an ellipse, passed twice."""
    angle = np.linspace(0.5, 0.5 + 3 * np.pi, 200)
    points = np.column_stack(
        (2 + np.cos(angle), 2 + width * np.sin(angle), np.full(200, 2.0))
    )
    if not closes:
        points = points[: np.argmax(angle > 2 * np.pi)]
    assert (_closing_line(points) is not None) is closes


def test_stored_map_gives_the_default_plots(map_directory):
    figures = map_figures(read_map(map_directory))
    assert set(figures) == {'map', 'onset'}
    *legends, _ = figures['map'].ci.items
    assert [label.text for part in legends for _, label in part.items] == [
        'Fold, period 1',
        'Period doubling, period 1',
        'Torus bifurcation, period 1',
        'Fold, period 2',
        'Period 1 stable',
        'Hopf bifurcation',
    ]


def test_unknown_model_is_rejected():
    with pytest.raises(ValueError, match='unknown model'):
        STUDY.updated(model='sym-shrt')


def test_proportions_of_the_rotor_belong_to_a_rotor_that_tilts():
    with pytest.raises(ValueError, match='needs the table'):
        STUDY.updated(model='mis-short')
    with pytest.raises(ValueError, match='no phases'):
        STUDY.updated(rotor={'span': 10, 'length': 12})
