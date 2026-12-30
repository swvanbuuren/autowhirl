"""Run a model executable in its own work directory.

Every run gets a fresh directory with:

- `fort.2`: the constants, written from a `Constants` object;
- `fort.3`: the start solution, if the run restarts from one;
- `start.dat`: the start orbit, if the run begins with one;
- `fort.7`, `fort.8`, `fort.9`: branch, solutions and diagnostics (AUTO);
- `auto.log`: AUTO's terminal output.
"""

import os
import resource
import shutil
import subprocess
import time
import warnings
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt

from autowhirl.auto.constants import Constants
from autowhirl.auto.files import read_branches
from autowhirl.branch import Branch

BIN_DIR_VARIABLE = 'AUTOWHIRL_BIN_DIR'
_DEFAULT_BIN_DIR = Path(__file__).parents[3] / 'build' / 'release' / 'bin'
# In seconds. A run with the film of a tilted journal can take over 10 minutes.
_TIMEOUT, _WATCH_INTERVAL = 3600.0, 0.5
_MEMORY = 2 * 1024**3  # bytes; the runs of all studies need less than 0.1 GB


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
    watch: Callable[[Branch], None] | None = None,
) -> RunResult:
    """Run AUTO for a model and read the branches it computed.

    Gives a warning if AUTO stopped because it did not converge; the branches
    then end too early. A run is stopped after ten minutes, and cannot use more
    than 2 GB of memory.

    Args:
        model: model name; the executable is `auto-<model>`.
        constants: AUTO constants, written to `fort.2`. They must limit the
            number of steps (`NMX`). Without `JAC`, AUTO uses the derivatives
            that the model supplies (`JAC = 1`).
        workdir: new or empty directory for the run.
        start: solution file to restart from, copied to `fort.3`; or a
            periodic orbit to start from (`IRS = 0`), with one row per time
            over exactly one period: the time and the states.
        watch: called twice per second during the run, with the part of the
            branch that AUTO has computed so far.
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

    log_file = workdir / 'auto.log'
    branch_file = workdir / 'fort.7'
    with (
        log_file.open('w', encoding='utf-8') as output,
        subprocess.Popen(
            [executable], cwd=workdir, stdout=output, stderr=subprocess.STDOUT
        ) as process,
    ):
        resource.prlimit(process.pid, resource.RLIMIT_AS, (_MEMORY, _MEMORY))
        try:
            _wait(process, branch_file, watch)
        except subprocess.TimeoutExpired as error:
            raise AutoError(f'{model}: no result after {_TIMEOUT} s') from error
        finally:
            process.kill()  # no effect if AUTO has finished

    log = log_file.read_text(encoding='utf-8')
    if process.returncode != 0 or not branch_file.is_file():
        tail = '\n'.join(log.splitlines()[-20:])
        raise AutoError(
            f'{model} failed with exit code {process.returncode} '
            f'in {workdir}:\n{tail}'
        )
    branches = tuple(read_branches(branch_file))
    if any(p.type == 'MX' for b in branches for p in b.special_points()):
        warnings.warn(
            f'{model}: AUTO did not converge and stopped early, see {workdir}',
            stacklevel=2,
        )
    return RunResult(workdir=workdir, branches=branches, log=log)


def _wait(
    process: subprocess.Popen[bytes],
    branch_file: Path,
    watch: Callable[[Branch], None] | None,
) -> None:
    """Wait until AUTO has finished, and show the growing branch meanwhile."""
    end = time.monotonic() + _TIMEOUT
    while True:
        try:
            process.wait(_WATCH_INTERVAL)
        except subprocess.TimeoutExpired:
            if time.monotonic() > end:
                raise
            # AUTO flushes the file after its header and after every point.
            if watch and branch_file.is_file():
                for branch in read_branches(branch_file):
                    watch(branch)
        else:
            return
