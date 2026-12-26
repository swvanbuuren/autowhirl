# Checking a run

`autowhirl.auto.run` raises `AutoError` if the executable is missing, the work
directory is not empty, the run takes longer than `timeout`, the exit code is
not zero or there is no `fort.7`. The last check matters: AUTO also exits with
code 0 after a start-up error, such as an unknown restart label. It has then
written no `fort.7`, and the reason is in the error message and in `auto.log`.

A run that returns normally can still have stopped too early. Check:

| Check | Where | What to look for |
|---|---|---|
| Did it converge? | Type of the last special point | `MX` means no. `run` does **not** raise an error for this |
| Did it get far enough? | Last point | A `UZ` or `EP` at the intended value. An `EP` after `NMX` steps means that the step limit was too low |
| Was it hard to compute? | `fort.9` | Repeated `NOTE:Retrying step`, or `NOTE:No convergence` |
| Is the stability reliable? | `fort.9`, periodic orbits | One multiplier must be 1. After `NOTE:Multiplier inaccurate` AUTO stops detecting bifurcations of the orbit: increase `NTST` |
| Were bifurcations missed? | Stability along the branch | A change of stability without a special point: use a smaller `DSMAX` |

If a run ends with `MX`, first try a smaller `DSMIN`, then a larger `NTST` for
periodic orbits or `ITNW = 7`. Also check that the model is still valid there.
