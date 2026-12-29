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

| Galerkin bearing, N = 24, M = 4 | Time |
|---|---|
| Force | 1000 |
| Force and derivatives | 1760 |
| The same, plain loops | 7900 |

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
- The Galerkin bearing costs about ten times as much as the hybrid one. Unrolling makes it
  4.5 times faster than loops.
- `std::simd` calculates the four axial functions side by side. With N = 20 this takes 1.6
  times less time than the scalar kernel (860 instead of 1461 ns for the force, 1578 instead
  of 2532 ns with derivatives).
- Contact costs more than any analytical bearing, because of its 31 nodes with an `exp` each.
  The plain loop also calculates the positions and weights of the nodes in every
  call. No early exit for a centered journal: a run takes seconds, and a branch would
  give nothing measurable.
- The file with all kernels compiles in about 5.5 s, most of it for the Galerkin
  bearing. That kernel takes about 58 kB, more than the 32 kB of the instruction cache; it is
  faster than loops nevertheless. The largest other kernel, all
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
For the Galerkin bearing `-O1`, `-O2` and `-O3` are equally fast. `-march=x86-64-v3`
gives 0.95 and 1.54 µs, up to 13% less, which does not justify the CPU check.

## GCC 16

- `<simd>` with link-time optimization is an internal compiler error ("tree code
  'decltype_type' is not supported in LTO streams"). LTO, which pybind11 adds by
  default, is therefore off for the Python module.
- `-fanalyzer` follows every path through the unrolled code, so its memory grows without
  practical bound. See below.

## The freeze of 2026-12-28

A computer with 16 GB of memory froze and had to be restarted. The journal shows memory
pressure from 21:56 until it ends at 22:24, without a hardware error and without the kernel
ending a process.

**Cause.** `mise run test:sanitize` compiled the tests with sanitizers and `-fanalyzer`, three
files at a time, next to a sweep of AUTO. The analyzer needs more than 5 GB for
`test_symmetric_rotor.cpp`, already without the Galerkin bearing, and passes 2.5 GB within 16 s for
a file with it. The memory and 8 GB of swap filled up, and nothing limited the compiler. The
kernels were not the cause: three stored runs of AUTO with Galerkin bearings, repeated under
a limit, need 13 MB each.

**Changes.**

- The analyzer checks only `cpp/tests/analyze.cpp`: every bearing, the contact and both rotors,
  with the smallest Galerkin bearing that contains all branches of the template. It takes
  7 s and 1.05 GB, and reports nothing.
- The sanitized tests are compiled without the analyzer and with `-g1`: at most 66 s and
  1.1 GB per file. All of `mise run test:sanitize` takes 73 s, and it reports nothing.
- `tools/limited.sh` limits all tasks together to 60% of the memory and no swap. A program
  that asked for 20 GB was ended after 7 s, while the computer remained usable. A test checks
  that every task that compiles or calculates uses it.
- A run of AUTO can use at most 2 GB (`auto/runner.py`).
- Arrays are always initialized. The kernel used `[[indeterminate]]` before, which is safe
  only as long as every element is written before it is read. The initialization costs 2 to 3%
  of the time of the Galerkin bearing, within the scatter of single runs.
- `tools/check_cpp.sh`, in `mise run lint` and the git hooks, rejects uninitialized
  variables, unsafe casts, manual memory and suppressed warnings.

## Generated code

`tests/test_kernels.py` disassembles the kernels as compiled for AUTO. They
contain no loops and call only `atan2`, for contact `exp`, for a negative
argument `sqrt`, and `memset` to initialize the arrays of the Galerkin bearing. The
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
