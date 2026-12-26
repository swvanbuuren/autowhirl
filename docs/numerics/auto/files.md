# AUTO files

AUTO's files are named after Fortran unit numbers. AUTO's own tools rename
them, which is why other AUTO material mentions `c.*`, `b.*`, `s.*` and `d.*`
files. `autowhirl.auto.run` keeps the `fort.*` names in the work directory.

| File | Other name | Written by | Content | Used here for |
|---|---|---|---|---|
| `fort.2` | `c.*` | Python | Constants, as `key = value` | Input, from `Constants` |
| `fort.3` | `s.*` | Python | Solutions to restart from, only if `start` is given | Input, a copy of an earlier `fort.8` |
| `fort.7` | `b.*` | AUTO | Header with the constants, then one line per point | `RunResult.branches`: diagrams, stability, special points |
| `fort.8` | `s.*` | AUTO | Full solution of every labelled point: states over the period, all parameters, branch direction | `RunResult.solutions_file`: restarts; later also orbit plots |
| `fort.9` | `d.*` | AUTO | Newton iterations, step sizes, eigenvalues, Floquet multipliers and warnings | `RunResult.diagnostics_file`: finding out why a run went wrong |
| `auto.log` | | Python | AUTO's terminal output: the labelled points and any start-up error | `RunResult.log`: error messages |

Only `fort.7` is read into Python objects so far. `fort.8` and `fort.9` are
available as paths.

## Columns of `fort.7`

| Column | Meaning | In `Branch` |
|---|---|---|
| 1 | Branch number, negative for periodic orbits | `number` |
| 2, `PT` | Point number, negative if the point is stable; starts again at 1 after 9999 | `points`, `stable` |
| 3, `TY` | Type code, see [Point types](point-types.md) | `types` |
| 4, `LAB` | Label, or 0 | `labels` |
| 5 | Principal continuation parameter, for example `PAR(1)` | `data` |
| 6 | Solution measure chosen with `IPLT`, for example `L2-NORM` | `data` |
| 7 and up | States: `U(1)`, ... for equilibria; their maxima `MAX U(1)`, ... for periodic orbits. Then the other parameters in `ICP`, with `PAR(11)` named `PERIOD` | `data` |

- **Stability is not always known.** A positive point number means "unstable
  or unknown". AUTO determines stability for equilibria (`IPS = 1`) and
  periodic orbits (`IPS = 2`), but not on two-parameter curves (`ISW = 2`),
  where `Branch.stable` is always false.
- **Not every state gets a column.** States are left out as soon as they and
  the parameters in `ICP` would together take more than seven columns.
  `fort.8` always holds all states.

!!! warning "Periodic orbits cannot be read yet"
    `read_branches` does not handle column names that contain a space, such as
    `MAX U(1)`. Reading the branch of a run with `IPS = 2` therefore raises
    `ValueError`, although AUTO's files are complete.
