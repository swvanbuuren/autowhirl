# AUTO-07p integration

AUTO-07p computes the equilibria, periodic orbits and their bifurcations. It
is used as a library with a file interface: models are C++ executables, and
Python writes their input and reads their output.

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
its state dimension, a right-hand side templated on the scalar type and
default start values. Executables are linked with GCC's runtime libraries
statically and only need the system C library.

## Running

`autowhirl.auto.run` gives every run a fresh work directory:

| File | Written by | Content |
|---|---|---|
| `fort.2` | Python | constants, in AUTO's `key = value` format |
| `fort.3` | Python | start solution, for restarts |
| `fort.7` | AUTO | branch: one line per point, labelled special points |
| `fort.8` | AUTO | full solutions at labelled points |
| `fort.9` | AUTO | diagnostics |
| `auto.log` | Python | AUTO's terminal output |

```python
from autowhirl.auto import Constants, run

constants = Constants(NDIM=2, IPS=1, ICP=[1], NMX=400, UZSTOP={1: 0.25})
result = run('ab', constants)
for point in result.branches[0].special_points():
    print(point.type, point.values['PAR(1)'])
```

Behaviour confirmed while setting this up:

- AUTO reads the `key = value` constants format from `fort.2` directly.
- When starting from the model (`IRS = 0`), AUTO calls `stpnt` first and then
  applies `PAR` and `U` from the constants. Parameters can therefore always
  be set from Python; `stpnt` only supplies defaults.
- In the branch file a negative point number marks a stable point.

## Toolchain check: the "ab" demo

AUTO's demo `ab` describes an exothermic reaction in a stirred tank:

\[
\begin{aligned}
\dot u_1 &= -u_1 + D\,(1 - u_1)\,e^{u_2}, \\
\dot u_2 &= -u_2 + B D\,(1 - u_1)\,e^{u_2} - \beta u_2,
\end{aligned}
\label{eq:ab}
\]

with the Damköhler number \(D\) as continuation parameter. On the
steady-state branch of \eqref{eq:ab}, parametrised by \(u_1\),

\[
u_2 = \frac{B u_1}{1 + \beta}, \qquad
D = \frac{u_1\, e^{-u_2}}{1 - u_1},
\]

and the Jacobian has trace and determinant

\[
\operatorname{tr} J = -2 - \beta - \frac{u_1}{1 - u_1} + B u_1, \qquad
\det J = -\frac{1}{1 - u_1}\,\bigl(B u_1 - 1 - \beta\bigr)
         + \frac{B u_1^2}{1 - u_1}.
\]

Folds lie where \(\det J = 0\), Hopf points where \(\operatorname{tr} J = 0\)
and \(\det J > 0\). For \(B = 14\), \(\beta = 1.5\) the test
`tests/test_ab_demo.py` checks that AUTO finds both folds and the single Hopf
point at these values, to a relative error of \(10^{-6}\):

| Point | \(D\) |
|---|---|
| Fold | 0.082394 |
| Fold | 0.044880 |
| Hopf | 0.058637 |

The second root of \(\operatorname{tr} J\) has \(\det J < 0\): a neutral
saddle, which AUTO correctly does not report as a Hopf point.
