"""Run a model executable in its own work directory.

Every run gets a fresh directory with:

- `fort.2`: the constants, written from a `Constants` object;
- `fort.3`: the start solution, if the run restarts from one;
- `fort.7`, `fort.8`, `fort.9`: branch, solutions and diagnostics (AUTO);
- `auto.log`: AUTO's terminal output.
"""

import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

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
    workdir: Path | None = None,
    start: Path | None = None,
    timeout: float = 600.0,
) -> RunResult:
    """Run AUTO for a model and read the branches it computed.

    Args:
        model: model name; the executable is `auto-<model>`.
        constants: AUTO constants, written to `fort.2`. Without `JAC`, AUTO
            uses the derivatives that the model supplies (`JAC = 1`).
        workdir: new or empty directory for the run; a temporary directory
            is created when omitted.
        start: solution file to restart from, copied to `fort.3`.
        timeout: seconds before the run is stopped.
    """
    executable = find_executable(model)
    if workdir is None:
        workdir = Path(tempfile.mkdtemp(prefix=f'autowhirl-{model}-'))
    workdir.mkdir(parents=True, exist_ok=True)
    if any(workdir.iterdir()):
        raise AutoError(f'work directory {workdir} is not empty')

    if constants.JAC is None:
        constants = constants.updated(JAC=1)
    constants.write(workdir / 'fort.2')
    if start is not None:
        shutil.copyfile(start, workdir / 'fort.3')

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
    return RunResult(
        workdir=workdir, branches=tuple(read_branches(branch_file)), log=log
    )
