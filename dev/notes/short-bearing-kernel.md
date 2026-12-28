# Short-bearing kernel: measurements

2026-12-28, GCC 16.2, 4-core x86-64 desktop. Repeat with `mise run bench`.

## Time

Median of five runs, in ns per evaluation with the build's settings (`-O3`), at
eccentricity 0.98:

| Calculation | Towards the wall (recurrence) | Away from the wall (series) |
|---|---|---|
| Force | 47 | 67 |
| Force and derivatives | 78 | 105 |
| Force and derivatives, plain loops | 114 | 2650 |

- Force and derivatives together cost about 1.6 times the force alone.
- The unrolled kernel is 1.5 times faster than the same equations with loops over
  small matrices, and 25 times faster for the series. Most of that second gain
  comes from Horner's scheme with constant coefficients instead of `pow`, not
  from unrolling.
- The file with all kernels compiles in about 1 s, and force and derivatives take
  about 3 kB of code. Unrolling has no drawback at this size.

## Compiler settings

Median of five runs, in ns, for force and derivatives:

| Settings | Recurrence | Series |
|---|---|---|
| `-O2` | 76 | 102 |
| `-O3` | 78 | 105 |
| `-O3 -fno-math-errno` | 79 | 108 |
| `-O3 -march=x86-64-v3` (FMA, AVX2) | 77 | 71 |
| Both | 77 | 71 |

Single runs scatter by about 10%, so only the gain of FMA in the series is real.

**Decision:** keep CMake's `-O3` for x86-64 without further flags. FMA needs a
CPU check or a fallback, and the force is not the bottleneck: the nine runs of
`mise run sym:short` take less than 3 s, most of it outside the kernel.
Measure again for the Galerkin bearing, which has far more arithmetic.

## Generated code

`tests/test_kernels.py` disassembles the kernels as compiled for AUTO. They
contain no loops and call only `atan2` and, for a negative argument, `sqrt`. The
bounds checks of the standard library are gone. "No backward jumps" from the
plan is too strict: GCC places rare branches at the end of a function and jumps
back from there. The test looks for cycles in the control flow instead.

It is a pytest rather than a CTest test, because finding cycles takes a few
lines in Python.

## Accuracy

`tests/reference/short_bearing.csv` holds force and derivatives from numerical
integration in 40 digits, for seven eccentricities up to 0.9999 and twelve
directions of the squeeze velocity. The kernel stays within 1e-11 up to 0.99 and
3e-10 at 0.9999. The equations of 2014 agree within 1e-10 of the largest element
in 20 random states with an eccentricity up to 0.95.

The reference integrals replace central differences as the second check of the
derivatives: they are independent of the closed form and far more accurate.
