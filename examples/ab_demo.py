"""Run the AUTO demo model "ab": equilibria, then orbits from the Hopf point.

Run with `mise run examples`, or `mise run examples --show` to open the plots.
"""

import argparse
import shutil
from pathlib import Path

from autowhirl.auto import Constants, RunResult, run
from autowhirl.branch import Branch
from autowhirl.plotting import bifurcation_diagram, save, show

CONSTANTS = Constants(
    NDIM=2, IPS=1, IRS=0, ILP=1, ICP=[1],
    NTST=50, NCOL=4, IAD=3, ISP=1, ISW=1, IPLT=0, NBC=0, NINT=0,
    NMX=400, NPR=400, MXBF=10, IID=2, ITMX=8, ITNW=5, NWTN=3, JAC=0,
    EPSL=1e-7, EPSU=1e-7, EPSS=1e-5,
    DS=0.01, DSMIN=1e-4, DSMAX=0.02, IADS=1,
    NPAR=3, UZSTOP={1: 0.25},
)  # fmt: skip


# The orbits approach a homoclinic orbit, whose period is infinite. Beyond this
# period the parameter changes less than AUTO's tolerance.
MAX_PERIOD = 8.0
OUTPUT = Path('build/examples')


def continuation(
    name: str, constants: Constants, start: Path | None = None
) -> tuple[RunResult, Branch]:
    """Run AUTO and print the special points of the branch."""
    workdir = OUTPUT / name
    shutil.rmtree(workdir, ignore_errors=True)
    result = run('ab', constants, workdir=workdir, start=start)
    (branch,) = result.branches
    print(f'{len(branch)} points on branch {branch.number}, in {workdir}')
    columns = [c for c in branch.columns if c != 'L2-NORM']
    print(' TY  LAB', *(f'{column:>12}' for column in columns))
    for point in branch.special_points():
        values = (f'{point.values[column]:12.7f}' for column in columns)
        print(f'{point.type:>3} {point.label:>4}', *values)
    return result, branch


def main() -> None:
    """Follow the equilibria and the periodic orbits, and plot both."""
    parser = argparse.ArgumentParser(description='Run the AUTO demo "ab"')
    parser.add_argument(
        '--show', action='store_true', help='open the plots in a window'
    )
    args = parser.parse_args()
    result, equilibria = continuation('ab', CONSTANTS)
    (hopf,) = [p for p in equilibria.special_points() if p.type == 'HB']
    _, orbits = continuation(
        'ab-orbits',
        CONSTANTS.updated(
            IPS=2, IRS=hopf.label, ICP=[1, 11], UZSTOP={11: MAX_PERIOD}
        ),
        start=result.solutions_file,
    )
    figures = {
        'ab': bifurcation_diagram(
            [equilibria, orbits],
            'U(1)',
            xlabel='Damköhler number D',
            ylabel='Conversion u₁ (maximum of orbits)',
        ),
        'ab-period': bifurcation_diagram(
            [orbits],
            'PERIOD',
            xlabel='Damköhler number D',
            ylabel='Period of the orbits',
        ),
    }
    for name, figure in figures.items():
        path = OUTPUT / 'plots' / f'{name}.png'
        save(figure, path)
        print(f'Diagram: {path}')
    if args.show:
        show(figures)


if __name__ == '__main__':
    main()
