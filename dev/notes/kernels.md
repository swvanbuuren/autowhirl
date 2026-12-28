# Kernels: measurements

2026-12-28, GCC 16.2, 4-core x86-64 desktop. Repeat with `mise run bench`.

## Time

Median of five runs, in ns per evaluation with the build's settings (`-O3`), at
eccentricity 0.98. The closed form is used for a journal that moves towards the
wall, and the series for one that moves away from it:

| Kernel | Closed form | Series |
|---|---|---|
| Short: force | 47 | 67 |
| Short: force and derivatives | 76 | 101 |
| Short: the same, plain loops | 119 | 2675 |
| Long: force | 61 | 62 |
| Long: force and derivatives | 103 | 124 |
| Long: the same, plain loops | 159 | 756 |
| Hybrid: force | 95 | 110 |
| Hybrid: force and derivatives | 168 | 194 |
| Hybrid: the same, plain loops | 525 | 3793 |

| Contact | Time |
|---|---|
| Force | 266 |
| Force and derivatives | 333 |
| Force, plain loops | 6030 |

- Force and derivatives together cost 1.5 to 2 times the force alone.
- The unrolled kernels are 1.5 to 3 times faster than the same equations with
  loops over small matrices, and 6 to 26 times for the series. Most of
  that second gain comes from Horner's scheme with constant coefficients instead of
  `pow`, not from unrolling.
- The hybrid bearing costs about as much as the short and the long one together.
- Contact costs more than any bearing, because of its 31 nodes with an `exp` each.
  The plain loop also calculates the positions and weights of the nodes in every
  call. No early exit for a centered journal: a run takes seconds, and a branch would
  give nothing measurable.
- The file with all kernels compiles in about 1.6 s. The largest kernel, all
  derivatives for the rotor on hybrid bearings with contact, takes about 7 kB.

## Compiler settings

For the short bearing: median of five runs, in ns, for force and derivatives:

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
contain no loops and call only `atan2`, for contact `exp` and, for a negative
argument, `sqrt`. The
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
