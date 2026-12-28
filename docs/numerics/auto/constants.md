# AUTO constants

These are all fields of `autowhirl.auto.Constants`. AUTO uses its default for
every constant that is not set. The defaults below are those of the pinned
AUTO version.

Parameters are numbered from 1: `PAR(1)` in AUTO is `par[0]` in the C++ model.
AUTO keeps some for itself in the runs used here: `PAR(11)` holds the period
and `PAR(12)` the angle at a torus bifurcation. `PAR(13)` holds the measure of the
solution that a model defines, for the rotor models the eccentricity ratio, and
for a periodic orbit its largest value on the mesh. Models should not use these
three for anything else.

!!! note "Set these in every run"
    `NDIM`, `IPS`, `ICP`, `NMX` and a suitable step size (`DS`, `DSMIN`,
    `DSMAX`). With AUTO's default `NMX = 0` there is no step limit, so
    `autowhirl.auto.run` refuses to run without a value for it.

## Names and start values

| Constant | Default | Meaning |
|---|---|---|
| `unames` | `{}` | Names for states, for example `{1: 'x'}`; used in the output and in `U` and `THU` |
| `parnames` | `{}` | Names for parameters, for example `{1: 'speed'}`; used in the output and in `ICP`, `THL` and `UZR` |
| `U` | `{}` | Start values of states; replaces those from `stpnt` or `fort.3`. Only for equilibria and constant solutions |
| `PAR` | `{}` | Parameter values; replaces those from `stpnt` or `fort.3` |

## Problem

| Constant | Default | Meaning |
|---|---|---|
| `NDIM` | 2 | Number of states; must match the model |
| `IPS` | 1 | Problem type: 1 for equilibria, 2 for periodic orbits. Others exist, such as 0 for algebraic equations without stability, 4 for boundary value problems and -2 for time integration |
| `IRS` | 0 | Start solution: 0 for the model's `stpnt`, a positive number for that label in `fort.3`, a negative number -n for the n-th solution in `fort.3` |
| `ILP` | 1 | Detect folds: 1 for on, 0 for off |
| `ICP` | `[1]` | Free parameters, by number or name. Equilibria need one; periodic orbits need one plus the period, `PAR(11)`. Following a bifurcation curve (`ISW = 2`) needs one more. AUTO adds the period itself, but only prints it if it is listed. Extra parameters at the end are printed, not varied |

## Discretisation

These only matter for periodic orbits and boundary value problems.

| Constant | Default | Meaning |
|---|---|---|
| `NTST` | 20 | Number of mesh intervals over one period; more is more accurate and slower |
| `NCOL` | 4 | Collocation points per interval, 2 to 7; 4 is recommended |
| `IAD` | 3 | Adapt the mesh every `IAD` steps; 0 keeps it fixed, which can give false solutions |

## Bifurcation detection and branch switching

| Constant | Default | Meaning |
|---|---|---|
| `ISP` | 2 | Which bifurcations to detect, see below. Folds are controlled by `ILP` |
| `ISW` | 1 | 1: follow the branch normally. -1: switch to the branch that begins at a `BP` or `PD` start point. 2: follow the start point itself (`LP`, `HB`, `PD`, `TR`) in two parameters. 3: follow a `BP` in three parameters. Going from an `HB` point to its periodic orbits needs `IPS = 2`, not `ISW = -1` |
| `IPLT` | 0 | Solution measure in column 6 of `fort.7`. 0: \(L_2\)-norm. i: maximum of state i. -i: its minimum. `NDIM` + i: its integral. 2 `NDIM` + i: its \(L_2\)-norm. For equilibria, i and -i both give the state itself |
| `NBC` | 0 | Number of boundary conditions, only for boundary value problems. Leave at 0: the C++ interface does not define any |
| `NINT` | 0 | Number of integral conditions, as `NBC` |

What `ISP` detects:

| `ISP` | Equilibria | Periodic orbits |
|---|---|---|
| 0 | Nothing | Nothing; no Floquet multipliers, so no stability either |
| 1 | `BP`, `HB` | Nothing, but multipliers are computed |
| 2 | `BP`, `HB` | `BP`, `PD`, `TR` |
| 3 | `BP` | `BP`; multipliers are computed |
| 4 | `BP`, `HB` | `PD`, `TR` |

## Run length and output

| Constant | Default | Meaning |
|---|---|---|
| `NMX` | 0 | Maximum number of steps per branch; 0 means no limit |
| `NPR` | 0 | Store the full solution every `NPR` steps as an `RG` point; 0 for special points only |
| `MXBF` | 10 | Equilibria only: follow the crossing branches at the first `MXBF` branch points in both directions; negative for one direction, 0 for none |
| `IID` | 2 | Detail in `fort.9`: 0 for nothing, 2 for normal, 3 to 5 for debugging. High values give very large files |

## Newton and corrector iterations

| Constant | Default | Meaning |
|---|---|---|
| `ITMX` | 9 | Maximum iterations to locate a special point |
| `ITNW` | 5 | Maximum Newton iterations per step; after that the step is halved and tried again. Use 5 to 7. `Constants` rejects values below 3: AUTO then makes a failed step larger instead of smaller and can retry forever |
| `NWTN` | 3 | Periodic orbits only: iterations with a fresh Jacobian; later ones reuse it |
| `JAC` | 0; `run` sets 1 | 0: AUTO computes derivatives by finite differences. 1: the model supplies them. -1: the model supplies only those for the states. Keep at 1: every C++ model supplies its [analytical derivatives](../derivatives.md), which are more accurate |

## Tolerances

| Constant | Default | Meaning |
|---|---|---|
| `EPSL` | 1e-7 | Relative tolerance for the parameters in Newton's method |
| `EPSU` | 1e-7 | Relative tolerance for the states in Newton's method |
| `EPSS` | 1e-5 | Relative tolerance along the branch for locating special points; 100 to 1000 times `EPSL` and `EPSU` |

## Step size

| Constant | Default | Meaning |
|---|---|---|
| `DS` | 0.01 | First step along the branch. The sign sets the direction |
| `DSMIN` | 0.005 | Smallest step, positive. If a step this small fails, the run ends with `MX` |
| `DSMAX` | 0.1 | Largest step, positive. If it is too large, AUTO can step over bifurcations |
| `IADS` | 1 | Adapt the step size every `IADS` steps; 0 keeps it fixed (not recommended) |

## Bounds

The run stops with `EP` when a bound is passed. The start point must lie
within the bounds.

| Constant | Default | Meaning |
|---|---|---|
| `RL0`, `RL1` | none | Lower and upper bound of the principal continuation parameter |
| `A0`, `A1` | none | Lower and upper bound of the solution measure (`IPLT`) |

## Parameters, weights, user points and stop conditions

| Constant | Default | Meaning |
|---|---|---|
| `NPAR` | 36 | Number of parameters. 36 is also the maximum. Not below the number of parameters of the model |
| `THL` | `{}` | Weights of parameters in the step length, normally 1. For periodic orbits the default is `{11: 0.0}`, so that a long period does not limit the step |
| `THU` | `{}` | Weights of states in the step length, normally 1 |
| `UZR` | `{}` | Store a `UZ` point where a parameter reaches a value: `{1: [2.0, 3.0]}`. A negative parameter number also stops the run |
| `UZSTOP` | `{}` | As `UZR`, but always stops the run. The last point is then `UZ`, not `EP` |
| `SP` | `[]` | Detection per type, in addition to `ILP` and `ISP`: `'HB'` turns it on, `'HB0'` off, and `'HB3'` also stops at the third |
| `STOP` | `[]` | Stop at the n-th point of a type: `['HB1', 'UZ3']` stops at whichever comes first |

## Restart bookkeeping

| Constant | Default | Meaning |
|---|---|---|
| `IBR` | 0 | Number of the first branch; 0 lets AUTO choose |
| `LAB` | 0 | First label; 0 lets AUTO choose |
| `IIS` | 3 | Where `fort.8` includes the branch direction, which switching branches needs. 3: at all points. 2: only at special points. 1: only where switching is possible. 0: never |

`Constants` leaves out AUTO's file name constants `e`, `s` and `sv`, because
every run uses the fixed `fort.*` names. `dat` names the file with a periodic
orbit to start from; `autowhirl.auto.run` sets it when it gets such an orbit. It
also leaves out `TY` and the constants for homoclinic orbits.
