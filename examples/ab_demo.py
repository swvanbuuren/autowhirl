"""Run the AUTO demo model "ab" and list the special points it finds.

Run with `mise run examples`.
"""

from pathlib import Path

from autowhirl.auto import Constants, run

CONSTANTS = Constants(
    NDIM=2, IPS=1, IRS=0, ILP=1, ICP=[1],
    NTST=50, NCOL=4, IAD=3, ISP=1, ISW=1, IPLT=0, NBC=0, NINT=0,
    NMX=400, NPR=400, MXBF=10, IID=2, ITMX=8, ITNW=5, NWTN=3, JAC=0,
    EPSL=1e-7, EPSU=1e-7, EPSS=1e-5,
    DS=0.01, DSMIN=1e-4, DSMAX=0.02, IADS=1,
    NPAR=3, UZSTOP={1: 0.25},
)  # fmt: skip


def main() -> None:
    """Run the continuation and print a table of the special points."""
    workdir = Path('build/examples/ab')
    if workdir.exists():
        for path in workdir.iterdir():
            path.unlink()
    result = run('ab', CONSTANTS, workdir=workdir)
    branch = result.branches[0]
    print(f'{len(branch)} points on branch {branch.number}, in {workdir}')
    print(f'{"TY":>3} {"LAB":>4} {"PAR(1)":>12} {"U(1)":>12} {"stable":>7}')
    for point in branch.special_points():
        stable = bool(branch.stable[point.index])
        print(
            f'{point.type:>3} {point.label:>4} '
            f'{point.values["PAR(1)"]:12.7f} {point.values["U(1)"]:12.7f} '
            f'{stable!s:>7}'
        )


if __name__ == '__main__':
    main()
