# Checking a run

`autowhirl.auto.run` raises `AutoError` if the executable is missing, the work
directory is not empty, the run takes longer than `timeout`, the exit code is
not zero or there is no `fort.7`. It raises `ValueError` if `NMX` is not set,
because AUTO then has no step limit. The check of `fort.7` matters: AUTO also exits with
code 0 after a start-up error, such as an unknown restart label. It has then
written no `fort.7`, and the reason is in the error message and in `auto.log`.

A run that returns normally can still have stopped too early. The
[studies](../../tasks.md#analyses) warn about the first, second and last of these
problems; for a run of your own, check all of them:

| Check | Where | What to look for |
|---|---|---|
| Did it converge? | Type of the last special point | `MX` means no. `run` gives a warning and returns the branch up to there |
| Did it get far enough? | Last point | A `UZ` or `EP` at the intended value. An `EP` after `NMX` steps means that the step limit was too low |
| Was it hard to compute? | `fort.9` | Repeated `NOTE:Retrying step`, or `NOTE:No convergence` |
| Is the stability reliable? | `fort.9`, periodic orbits | One multiplier must be 1. After `NOTE:Multiplier inaccurate` AUTO stops detecting bifurcations of the orbit: increase `NTST` |
| Were bifurcations missed? | Stability along the branch | A change of stability [without a special point](../accuracy.md#points-that-auto-misses): use a smaller `DSMAX` |

If a run ends with `MX`, first try a smaller `DSMIN`, then a larger `NTST` for
periodic orbits or `ITNW = 7`. Also check that the model is still valid there.
