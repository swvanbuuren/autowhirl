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

**Decision of 2026-12-30:** `-O3 -march=x86-64-v3`, if the CPU that builds supports it. CMake
checks this, and builds plain x86-64 otherwise. The film of a tilted journal is then 2.4 times
faster ([below](#film-of-a-tilted-journal)). For the other bearings the gain is small: the nine
runs of `mise run sym:short` take less than 3 s, most of it outside the kernel.
For the Galerkin bearing `-O1`, `-O2` and `-O3` are equally fast. `-march=x86-64-v3`
gives 0.95 and 1.54 µs, up to 13% less.

## Film of a tilted journal

2026-12-30, medians of 15 times 200 evaluations at one state, in µs per bearing:

| N, M, K | Force | Force and derivatives | Both with `-march=x86-64-v3` |
|---|---|---|---|
| 16, 6, 6 | 58 | 91 | 35, 51 |
| 16, 8, 8 | 121 | 176 | 50, 73 |
| 24, 8, 8 | 173 | 254 | 72, 105 |

The parts for N = 16, M = K = 8, with the flags of the build and with `-march=x86-64-v3`:

| Part | Build | v3 |
|---|---|---|
| Matrix and factorization | 107 | 41 |
| Pressure | 7 | 6 |
| Scan and correction of the boundaries | 6 | 4 |
| Four adjoint solutions | 34 | 13 |
| Products with the derivatives | 18 | 8 |

- **v3 gives a factor of 2.4,** much more than the 13% of the aligned bearing: the CPU
  (Haswell) starts one addition per cycle without FMA, and two multiplications with addition with it.
  The vectors are also twice as wide.
- Two columns of the matrix at a time instead of one: factorization from 61 to 41 µs with v3. One
  column alone waits for its own additions.
- The four adjoint systems side by side instead of one after the other: from 22 to 13 µs with v3.
- The positive pressure costs only 3 to 6% of the time.
- Not done: the products of the harmonics -2 to 2 are calculated twice, once for each end of the
  elimination. This is estimated at 10% of the factorization.
- The contact takes 4.4 µs. The kernels compile in 9 s, 3 s more than without this film.
- The compiler leaves a few bounds checks, where an index is known only at run time.
- The benchmark in `mise run bench` has the size in `models.hpp`. The other values are from a script
  that is not in the repository.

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
directions of the squeeze velocity. The kernel stays within 1e-11. The equations of 2014 agree within 1e-10 of the largest element
in 20 random states with an eccentricity up to 0.95.

Until 2026-12-30 the error reached 1.7e-9 at 0.9999, with and without FMA, although the limit
of the test was 3e-10: the 84 states missed the worst ones. FMA changed the rounding, and the test
failed. The cause was B = (1 - eps_t)(1 + eps_t), rounded independently of D; with
B = D + eps_n^2 the largest error of 200,000 random motions is 4e-12. The long bearing does not
gain from it (at most 1e-10 with the old form, 2e-10 with the new one) and is unchanged.

The reference integrals replace central differences as the second check of the
derivatives: they are independent of the closed form and far more accurate.
