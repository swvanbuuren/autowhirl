"""Command line: run studies and plot stored results.

`autowhirl run` is behind the tasks of the models, such as
`mise run sym:short` (docs/tasks.md).
"""

import argparse
import dataclasses
import itertools
import logging
import os
import sys
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
lazy import pyqtgraph as pg

from autowhirl.auto import AutoError, find_executable
from autowhirl.characteristics import characteristics
from autowhirl.curves import calculate_map, read_map
from autowhirl.integration import IntegrationSettings, Motions, motion_name
from autowhirl.models import BEARINGS, MODELS
from autowhirl.plotting import (
    bearing_figures,
    case_figures,
    equilibria,
    map_figures,
    overviews,
    save,
    show,
)
from autowhirl.study import (
    Case,
    Contact,
    Result,
    Study,
    calculate,
    find_hopf_points,
    integrate,
    read_result,
)

OUTPUT = Path('build')
# The small diagrams of a sweep need fewer speeds than that of a single case.
_SWEEP_SPEEDS = 10


def main(arguments: Sequence[str] | None = None) -> None:
    """Run the command line; the exit status is 1 if a case failed."""
    args = _parser().parse_args(arguments)
    args.command(args)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='autowhirl', description=__doc__)
    commands = parser.add_subparsers(required=True)

    run = commands.add_parser(
        'run',
        help='run a study',
        description='Without --unbalance, --sweep or --map: only the Hopf '
        'points.',
    )
    run.add_argument('study', type=Path, help='study file (TOML)')
    run.add_argument('--load', type=float, help='only this load F0*')
    run.add_argument('--kappa', type=float, help='slenderness R/L')
    run.add_argument(
        '--phase',
        type=float,
        help='only this angle between the unbalances at both bearings, in '
        'degrees (rotors that tilt)',
    )
    cases = run.add_mutually_exclusive_group()
    cases.add_argument(
        '--unbalance', type=float, help='follow the orbits for this unbalance'
    )
    cases.add_argument(
        '--sweep', action='store_true', help='follow the orbits of all cases'
    )
    cases.add_argument(
        '--map',
        type=float,
        metavar='LOAD',
        help='follow the bifurcations in speed and unbalance for this load',
    )
    run.add_argument(
        '--contact', action='store_true', help='add asperity contact'
    )
    run.add_argument(
        '--friction',
        type=float,
        help='add asperity contact with this friction coefficient',
    )
    run.add_argument(
        '--tilted-film',
        action='store_true',
        help='include the tilt of the journals within their bearings in the '
        'lubricant film (misaligned rotor on Galerkin bearings)',
    )
    run.add_argument(
        '--integrate',
        action='store_true',
        help='with --unbalance or --sweep: add the quasi-periodic and chaotic '
        'motions, by integration in time',
    )
    run.set_defaults(command=_run)

    bearings = commands.add_parser(
        'bearings', help='compare load, stiffness and damping of the bearings'
    )
    bearings.add_argument(
        '--kappa', type=float, default=0.5, help='slenderness R/L'
    )
    bearings.set_defaults(command=_bearings)

    plot = commands.add_parser('plot', help='plot stored results again')
    plot.add_argument(
        'result', type=Path, help='directory of one case, or of a whole study'
    )
    plot.set_defaults(command=_plot)

    for command in (run, bearings, plot):
        command.add_argument(
            '--show', action='store_true', help='open the plots in a window'
        )
    return parser


def _run(args: argparse.Namespace) -> None:
    changes = {
        'loads': args.load and (args.load,),
        'kappa': args.kappa,
        'phases': None if args.phase is None else (args.phase,),
        'unbalances': None if args.unbalance is None else (args.unbalance,),
        'tilted_film': args.tilted_film or None,
    }
    several = args.sweep or args.unbalance is not None
    if args.integrate and not several:
        sys.exit('--integrate needs --unbalance or --sweep')
    study = Study.read(args.study)
    if args.contact or args.friction is not None:
        changes['contact'] = (study.contact or Contact()).model_dump()
        if args.friction is not None:
            changes['contact']['friction'] = args.friction
    study = study.updated(
        **{key: value for key, value in changes.items() if value is not None}
    )
    contact = study.contact
    model = MODELS[study.model]
    output = OUTPUT / study.executable()
    print(f'{model.title}, kappa = {study.kappa:g}')
    if study.tilted_film:
        print('Film of tilted journals')
    if contact:
        print(
            f'Contact: coefficient {contact.coefficient:g}, '
            f'clearance {contact.clearance:g}, friction {contact.friction:g}'
        )
    if args.map is not None:
        _run_map(study, args.map, output, show_figures=args.show)
    elif several:
        _run_cases(
            study, output, integrated=args.integrate, show_figures=args.show
        )
    else:
        _run_hopf(study, output, show_figures=args.show)


def _run_hopf(study: Study, output: Path, *, show_figures: bool) -> None:
    tilting = MODELS[study.model].journals > 1
    print('    load Hopf speed  eccentricity  whirl/speed' + '  mode' * tilting)
    results = []
    for case in study.updated(unbalances=(0,)).cases():
        result = find_hopf_points(study, case, output / 'hopf' / case.name)
        results.append(result)
        (run,) = result.runs
        for point in run.points('HB'):
            values = run.spectrum(point).values
            critical = min(values, key=lambda value: abs(value.real))
            speed = point.values['speed']
            print(
                f'{case.load:8g} {speed:10.5f} '
                f'{point.values["eccentricity"]:13.5f} '
                f'{abs(critical.imag) / speed:12.4f}'
                + (f'  {result.hopf_mode(point)}' if tilting else '')
            )
        if not run.points('HB'):
            print(f'{case.load:8g}  none up to speed {study.last_speed:g}')
    _finish(
        {'equilibria': equilibria(results)}, output, show_figures=show_figures
    )


def _run_cases(
    study: Study, output: Path, *, integrated: bool, show_figures: bool
) -> None:
    """Calculate the cases in parallel; the others go on if one fails.

    A single case shows the progress of AUTO.
    """
    find_executable('ab')  # fails here if the models are not built
    cases = study.cases()
    directories = [output / case.name for case in cases]
    settings = None
    if integrated:
        settings = IntegrationSettings()
        if len(cases) > 1:
            settings = dataclasses.replace(settings, speeds=_SWEEP_SPEEDS)
    failed = []
    with ProcessPoolExecutor(os.process_cpu_count()) as pool:
        if len(cases) == 1:
            logging.basicConfig(format='%(message)s', stream=sys.stdout)
            logging.getLogger('autowhirl').setLevel(logging.INFO)
            calculate_all = map
        else:
            calculate_all = pool.map
        errors = calculate_all(
            _run_case,
            itertools.repeat(study),
            cases,
            directories,
            itertools.repeat(settings),
        )
        for number, (case, directory, error) in enumerate(
            zip(cases, directories, errors, strict=True), start=1
        ):
            print(f'\nCase {number} of {len(cases)}: {directory}')
            _report(read_result(directory))
            if error:
                failed.append(case.name)
                print(f'  failed: {error}')
    results = [read_result(directory) for directory in directories]
    if len(cases) > 1:
        _finish(overviews(results), output, show_figures=show_figures)
    else:
        _finish(
            case_figures(results[0]), directories[0], show_figures=show_figures
        )
    if failed:
        sys.exit(f'{len(failed)} of {len(cases)} cases failed: {failed}')


def _run_map(
    study: Study, load: float, output: Path, *, show_figures: bool
) -> None:
    phase = f'_phase={study.phases[0]:g}' if study.rotor else ''
    directory = output / f'map_load={load:g}{phase}_kappa={study.kappa:g}'
    if study.contact and study.contact.friction:
        directory = directory.with_name(
            f'{directory.name}_friction={study.contact.friction:g}'
        )
    with ProcessPoolExecutor(os.process_cpu_count()) as pool:
        result = calculate_map(study, load, directory, pool)
    print('type  period  speed          unbalance')
    for curve in result.curves:
        print(
            f'{curve.type:>4} {curve.period:7}  '
            f'{curve.speed.min():6.3f} - {curve.speed.max():6.3f}  '
            f'{curve.unbalance.min():.4f} - {curve.unbalance.max():.4f}'
        )
    _finish(map_figures(result), directory, show_figures=show_figures)


def _run_case(
    study: Study,
    case: Case,
    directory: Path,
    settings: IntegrationSettings | None,
) -> str | None:
    """Calculate and plot one case; return the message if AUTO failed.

    With settings, the gaps between its motions are integrated as well.
    """
    error = None
    try:
        calculate(study, case, directory)
    except AutoError as problem:
        error = str(problem).splitlines()[0]  # the rest is in auto.log
    if settings:
        integrate(directory, settings)
    _save(case_figures(read_result(directory)), directory)
    return error


def _report(result: Result) -> None:
    """Print the special points of a case."""
    for run in result.runs:
        for point in run.branch.special_points():
            print(
                f'  {run.name:14} {point.type:>2} '
                f'{point.values["speed"]:10.5f} '
                f'{point.values["eccentricity"]:9.5f}'
            )

    if result.motions:
        _report_motions(result.motions)


def _report_motions(motions: Motions) -> None:
    """Print the ranges of speed with the same type of motion."""
    print('  integrated: motion, speeds, largest eccentricity')
    for rising, name in ((True, 'rising'), (False, 'falling')):
        rows = np.flatnonzero(motions.rising == rising).tolist()
        for (kind, period), group in itertools.groupby(
            rows, lambda i: (motions.types[i], motions.periods[i])
        ):
            part = list(group)
            first, last = motions.speeds[part[0]], motions.speeds[part[-1]]
            print(
                f'  {name:8} {motion_name(kind, period):14} '
                f'{first:8.3f} - {last:6.3f} '
                f'{motions["eccentricity"][part].max():9.5f}'
            )


def _bearings(args: argparse.Namespace) -> None:
    eccentricities = (0.1, 0.3, 0.5, 0.7, 0.9)
    print(
        'Load capacity for eccentricity', *(f'{e:9g}' for e in eccentricities)
    )
    for bearing in BEARINGS:
        load = characteristics(bearing, eccentricities, args.kappa).load
        print(f'{bearing:30}', *(f'{value:9.4f}' for value in load))
    _finish(
        bearing_figures(args.kappa),
        OUTPUT / 'bearings' / f'kappa={args.kappa:g}',
        show_figures=args.show,
    )


def _plot(args: argparse.Namespace) -> None:
    if (args.result / 'map.json').is_file():
        figures = map_figures(read_map(args.result))
    elif (args.result / 'result.json').is_file():
        figures = case_figures(read_result(args.result))
    else:
        files = sorted(args.result.glob('*/result.json'))
        if not files:
            sys.exit(f'no results in {args.result}')
        results = [read_result(file.parent) for file in files]
        figures = overviews(results)
    _finish(figures, args.result, show_figures=args.show)


def _finish(
    figures: dict[str, pg.GraphicsLayoutWidget],
    directory: Path,
    *,
    show_figures: bool,
) -> None:
    _save(figures, directory)
    print(f'\nPlots: {directory / "plots"}')
    if show_figures:
        show(figures)


def _save(figures: dict[str, pg.GraphicsLayoutWidget], directory: Path) -> None:
    for name, figure in figures.items():
        save(figure, directory / 'plots' / f'{name}.png')
