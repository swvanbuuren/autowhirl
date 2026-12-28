# AUTO-07p integration

AUTO-07p computes the equilibria, periodic orbits and their bifurcations. It
is used as a library with a file interface: models are C++ executables, and
Python writes their input and reads their output.

This page explains how a run works and the terms AUTO uses. The other pages
are for looking things up:

| Page | Answers |
|---|---|
| [Files](files.md) | What are `fort.2` to `fort.9`, and what do their columns mean? |
| [Point types](point-types.md) | What do `LP`, `HB`, `PD` and the other codes mean? |
| [Constants](constants.md) | What does each constant do, and what is its default? |
| [Checking a run](checking.md) | Can I trust this result? |
| [Demo model](demo.md) | How do we know that the toolchain works? |

## From input to results

AUTO follows a *branch*: a curve of solutions along which a parameter
changes. It starts from one known solution, takes small steps along the curve,
corrects each step with Newton's method, and watches for bifurcations on the
way. One run looks like this:

```mermaid
flowchart TB
  model["C++ model<br/>equations, default start values"]
  python["Python<br/>Constants, optional start solution"]
  auto["auto-&lt;model&gt;<br/>AUTO continuation"]
  model -- "compiled in" --> auto
  python -- "fort.2: constants" --> auto
  python -- "fort.3: start solution" --> auto
  auto --> f7["fort.7<br/>branch"]
  auto --> f8["fort.8<br/>labelled solutions"]
  auto --> f9["fort.9<br/>diagnostics"]
  auto --> log["auto.log<br/>terminal output"]
  f7 --> post["Branch objects<br/>post-processing"]
  f7 --> check["Checking the run"]
  f9 --> check
  log --> check
  f8 -- "fort.3 of the next run" --> next["Restart from a label"]
```

1. **Start.** With `IRS = 0` AUTO starts from the values in the model's
   `stpnt`, overridden by `U` and `PAR`, or from a periodic orbit in a file
   (`dat`). With any other `IRS` it starts from a solution in `fort.3`.
2. **Continuation.** AUTO writes one line to `fort.7` for every step. Special
   points and requested points also get a *label*, and their full solution goes
   to `fort.8`.
3. **Stop.** The run ends at the step limit (`NMX`), at a bound or stop
   condition, or when Newton's method no longer converges.
4. **Next run.** A labelled solution can start another run, for example to
   follow the periodic orbits that begin at a Hopf point. This is how a full
   bifurcation diagram is built up.

## Terms

| Term | Meaning |
|---|---|
| Branch (`BR`) | One continuous curve of solutions; AUTO's manual also says *family* |
| Point (`PT`) | One computed solution on a branch, numbered from 1 |
| Label (`LAB`) | Number of a point that is stored in `fort.8`; 0 for all other points |
| Type (`TY`) | What kind of point it is, see [Point types](point-types.md) |
| Free parameter | A parameter that AUTO varies, listed in `ICP`. The first one is the *principal* continuation parameter |
| Pseudo-arclength step | Step length along the branch itself, not along the parameter. This lets AUTO follow a branch around a fold |
| Solution measure | One number that represents a whole solution, by default the \(L_2\)-norm. It is the usual vertical axis of a bifurcation diagram |
| Floquet multipliers | Growth factors of small disturbances over one period. An orbit is stable if all of them lie inside the unit circle, except the one that always equals 1 |
| Mesh, collocation | How AUTO represents a periodic orbit: `NTST` intervals with a polynomial of degree `NCOL` on each |

## Running

The tasks of the [models](../../tasks.md#analyses) run complete studies. For
anything else, `autowhirl.auto.run` runs a model with a set of constants in an
empty work directory and reads back the branches.

```python
from pathlib import Path

from autowhirl.auto import Constants, run

constants = Constants(NDIM=2, IPS=1, ICP=[1], NMX=400, UZSTOP={1: 0.25})
result = run('ab', constants, Path('build/ab'))
for point in result.branches[0].special_points():
    print(point.type, point.values['PAR(1)'])
```

Behaviour confirmed while setting this up:

- AUTO reads the `key = value` constants format from `fort.2` directly.
- When starting from the model (`IRS = 0`), AUTO calls `stpnt` first and then
  applies `PAR` and `U` from the constants. Parameters can therefore always
  be set from Python; `stpnt` only supplies defaults.
- In the branch file a negative point number marks a stable point; a
  positive one means [unstable or unknown](files.md#columns-of-fort7).

## Build

CMake downloads AUTO-07p at a pinned commit (checksum verified) and compiles
its Fortran sources into a static library: the continuation code, BLAS and
LAPACK, and AUTO's C interface. AUTO's configure script, Python package and
GUI are not used.

Each model is one executable, `auto-<model>`, built from a C++ file in
`cpp/auto/`:

```cpp
#include <autowhirl/auto/interface.hpp>
#include <autowhirl/models/ab.hpp>

AUTOWHIRL_AUTO_MODEL(autowhirl::models::AB);
```

`AUTOWHIRL_AUTO_MODEL` defines the table of user functions (`func`, `stpnt`,
`bcnd`, `icnd`, `fopt`, `pvls`) that AUTO's driver calls. A model supplies
its number of states and parameters, a right-hand side templated on the scalar
type, the analytical derivatives with respect to the states and the parameters,
and default start values. Executables are linked with GCC's runtime libraries
statically and only need the system C library.

## Further reading

AUTO's manual is `doc/auto.tex` in the
[AUTO-07p repository](https://github.com/auto-07p/auto-07p). Its chapters
"Description of AUTO-Constants" and "Output Files" are the source for these
pages, together with AUTO's code.
