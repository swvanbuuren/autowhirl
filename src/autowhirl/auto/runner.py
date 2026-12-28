"""Run a model executable in its own work directory.

Every run gets a fresh directory with:

- `fort.2`: the constants, written from a `Constants` object;
- `fort.3`: the start solution, if the run restarts from one;
- `start.dat`: the start orbit, if the run begins with one;
- `fort.7`, `fort.8`, `fort.9`: branch, solutions and diagnostics (AUTO);
- `auto.log`: AUTO's terminal output.
"""

import os
import shutil
import subprocess
import warnings
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt

from autowhirl.auto.constants import Constants
from autowhirl.auto.files import read_branches
from autowhirl.branch import Branch

BIN_DIR_VARIABLE = 'AUTOWHIRL_BIN_DIR'
_DEFAULT_BIN_DIR = Path(__file__).parents[3] / 'build' / 'release' / 'bin'


class AutoError(RuntimeError):
    """AUTO failed: missing executable, non-zero exit or missing output."""


@dataclass(frozen=True, slots=True, kw_only=True)
class RunResult:
    """The outcome of one AUTO run.

    Attributes:
        workdir: the run directory, holding AUTO's files.
        branches: the branches AUTO computed, from `fort.7`.
        log: AUTO's terminal output, also saved as `auto.log`.
    """

    workdir: Path
    branches: tuple[Branch, ...]
    log: str

    @property
    def solutions_file(self) -> Path:
        """AUTO's solutions file (`fort.8`), the start for a restart."""
        return self.workdir / 'fort.8'

    @property
    def diagnostics_file(self) -> Path:
        """AUTO's diagnostics file (`fort.9`)."""
        return self.workdir / 'fort.9'


def find_executable(model: str) -> Path:
    """Return the AUTO executable of a model, e.g. `ab` -> `auto-ab`.

    Looks in `$AUTOWHIRL_BIN_DIR` (set by mise), else in `build/release/bin`
    of the source tree.
    """
    bin_dir = Path(os.environ.get(BIN_DIR_VARIABLE, _DEFAULT_BIN_DIR))
    path = bin_dir / f'auto-{model}'
    if not path.is_file():
        raise AutoError(f'{path} not found; build it with `mise run build`')
    return path


def run(
    model: str,
    constants: Constants,
    workdir: Path,
    *,
    start: Path | npt.NDArray[np.float64] | None = None,
    timeout: float = 600.0,
) -> RunResult:
    """Run AUTO for a model and read the branches it computed.

    Gives a warning if AUTO stopped because it did not converge; the branches
    then end too early.

    Args:
        model: model name; the executable is `auto-<model>`.
        constants: AUTO constants, written to `fort.2`. They must limit the
            number of steps (`NMX`). Without `JAC`, AUTO uses the derivatives
            that the model supplies (`JAC = 1`).
        workdir: new or empty directory for the run.
        start: solution file to restart from, copied to `fort.3`; or a
            periodic orbit to start from (`IRS = 0`), with one row per time
            over exactly one period: the time and the states.
        timeout: seconds before the run is stopped.
    """
    executable = find_executable(model)
    if constants.NMX is None:
        raise ValueError('set NMX: without it AUTO has no step limit')
    workdir.mkdir(parents=True, exist_ok=True)
    if any(workdir.iterdir()):
        raise AutoError(f'work directory {workdir} is not empty')

    if constants.JAC is None:
        constants = constants.updated(JAC=1)
    if isinstance(start, Path):
        shutil.copyfile(start, workdir / 'fort.3')
    elif start is not None:
        np.savetxt(workdir / 'start.dat', start, fmt='%.17e')
        constants = constants.updated(dat='start.dat')
    constants.write(workdir / 'fort.2')

    try:
        completed = subprocess.run(
            [executable],
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise AutoError(f'{model}: no result after {timeout} s') from error

    log = completed.stdout + completed.stderr
    (workdir / 'auto.log').write_text(log, encoding='utf-8')
    branch_file = workdir / 'fort.7'
    if completed.returncode != 0 or not branch_file.is_file():
        tail = '\n'.join(log.splitlines()[-20:])
        raise AutoError(
            f'{model} failed with exit code {completed.returncode} '
            f'in {workdir}:\n{tail}'
        )
    branches = tuple(read_branches(branch_file))
    if any(p.type == 'MX' for b in branches for p in b.special_points()):
        warnings.warn(
            f'{model}: AUTO did not converge and stopped early, see {workdir}',
            stacklevel=2,
        )
    return RunResult(workdir=workdir, branches=branches, log=log)
