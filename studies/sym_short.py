"""Hopf study of the balanced symmetric rotor on short bearings.

For each load AUTO follows the equilibria with increasing speed and finds the
Hopf point where whirl begins (docs/theory/rotor-symmetric.md).

Run with `mise run sym:short`; `--help` lists the options.
"""

import argparse
import dataclasses
import shutil
from pathlib import Path
from typing import Annotated

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from autowhirl.auto import Constants, read_spectra, run
from autowhirl.branch import Branch
from autowhirl.plotting import bifurcation_diagram, save, show
from autowhirl.start import short_bearing_equilibrium

LOADS = (0.5, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0)
FIRST_SPEED, LAST_SPEED = 0.01, 20.0
OUTPUT = Path('build/sym-short')
CONSTANTS = Constants(
    NDIM=4, IPS=1, IRS=0, ILP=1, ICP=[1], ISP=1, NMX=5000,
    EPSL=1e-10, EPSU=1e-10, EPSS=1e-8, DS=1e-3, DSMIN=1e-6, DSMAX=0.02,
    UZSTOP={1: LAST_SPEED},
)  # fmt: skip

type Positive = Annotated[float, Field(gt=0, allow_inf_nan=False)]


class Case(BaseModel):
    """The parameters of one run."""

    model_config = ConfigDict(extra='forbid', frozen=True)

    load: Positive
    kappa: Positive


def equilibria(case: Case) -> Branch:
    """Follow the equilibria and print the Hopf points."""
    x, y = short_bearing_equilibrium(FIRST_SPEED, case.load, case.kappa)
    constants = CONSTANTS.updated(
        U={1: x, 2: 0.0, 3: y, 4: 0.0},
        PAR={1: FIRST_SPEED, 2: case.load, 3: 0.0, 4: case.kappa},
    )
    workdir = OUTPUT / f'load={case.load:g}_kappa={case.kappa:g}'
    shutil.rmtree(workdir, ignore_errors=True)
    result = run('sym-short-balanced', constants, workdir=workdir)
    (branch,) = result.branches
    eccentricity = np.hypot(branch['U(1)'], branch['U(3)'])
    branch = dataclasses.replace(
        branch,
        columns=(*branch.columns, 'eccentricity'),
        data=np.column_stack((branch.data, eccentricity)),
    )
    (spectra,) = read_spectra(result.diagnostics_file)
    eigenvalues = {spectrum.index: spectrum.values for spectrum in spectra}
    points = branch.special_points()
    hopf = [point for point in points if point.type == 'HB']
    for point in hopf:
        speed = point.values['PAR(1)']
        critical = min(eigenvalues[point.index], key=lambda v: abs(v.real))
        print(
            f'{case.load:8g} {speed:10.5f} '
            f'{point.values["eccentricity"]:13.5f} '
            f'{abs(critical.imag) / speed:12.4f}'
        )
    if not hopf:
        print(f'{case.load:8g}  no Hopf point up to speed {LAST_SPEED:g}')
    if points[-1].type != 'UZ':
        print(f'AUTO stopped early ({points[-1].type}), see {workdir}')
    return branch


def main() -> None:
    """Run the cases, print the Hopf points and plot the equilibria."""
    parser = argparse.ArgumentParser(
        prog='mise run sym:short',
        description='Hopf points of a balanced rotor on two short bearings',
    )
    parser.add_argument(
        '--load', type=float, help='only this load F0*; default: 0.5 to 8'
    )
    parser.add_argument(
        '--kappa', type=float, default=0.5, help='slenderness R/L (0.5)'
    )
    parser.add_argument(
        '--show', action='store_true', help='open the plots in a window'
    )
    args = parser.parse_args()
    loads = LOADS if args.load is None else (args.load,)
    cases = [Case(load=load, kappa=args.kappa) for load in loads]

    print(f'kappa = {args.kappa:g}')
    print('    load Hopf speed  eccentricity  whirl/speed')
    branches = [equilibria(case) for case in cases]
    figure = bifurcation_diagram(
        branches,
        'eccentricity',
        xlabel='Speed Ω*',
        ylabel='Eccentricity ratio ε',
        names=[f'F₀* = {case.load:g}' for case in cases],
    )
    path = OUTPUT / 'plots' / 'equilibria.png'
    save(figure, path)
    print(f'Diagram: {path}')
    if args.show:
        show({'Equilibria': figure})


if __name__ == '__main__':
    main()
