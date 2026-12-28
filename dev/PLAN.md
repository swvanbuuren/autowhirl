# Plan: autowhirl, rotor-bearing bifurcation analysis rebuilt from scratch

Draft 26, 2026-12-28. Phase 0 is done, released as v0.1.0; phases 1 to 4 are
implemented, and so is phase 5, except for the user's review (section 9).
Section 10 lists where each decision is recorded.

## 1. Goal and ground rules

Rebuild the 2014 analysis as new code. The legacy setup is reference
material only: nothing from it is copied in, wrapped or called.

- **C++:** the rotor and bearing models, built as AUTO-07p equation programs
  and as a pybind11 module.
- **Python:** everything else: start solutions, running AUTO, sweeps, reading
  results, post-processing and plots with mlpyqtgraph.
- **AUTO-07p** does the continuation and bifurcation work. MATLAB and the
  AUTO command-line scripts (`*.auto`) are not used.
- **Math first.** No bearing, contact or rotor model is implemented before its
  equations are in the documentation (section 7). Code and tests cite those
  equations by label.
- **One command per task.** mise bootstraps the toolchain and runs every task:
  build, test, lint, docs, the example and one task per rotor-bearing model
  (section 6).
- **Every analysis ends in plots.** Each study and example shows preconfigured
  plots, such as its bifurcation diagram, without any plotting code from the
  user (section 8).
- **Debian-based Linux only** (Debian, Ubuntu and derivatives), x86-64.
  Nothing in the code, build or docs accounts for macOS or Windows.

Done means: one command reproduces and plots the 2014 cases; the analytical
bearing models (short, long, hybrid) with asperity contact are available for
any rotor model; and a new model only needs a theory page, a C++ model file,
a registry entry that names its states, parameters and default plot
quantities, and a results page.

## 2. Model scope

| Model | Source of the equations | Phase |
|---|---|---|
| Short bearing (Ocvirk) | Thesis eq. 4.22, corrected (see the errata, section 7); impedance form after van de Vrande | 2 |
| Long bearing (Sommerfeld, Gross boundary condition) | Thesis eq. 4.23, corrected (see the errata, section 7) | 4 |
| Hybrid short + long bearing | van de Vrande (2001), eq. 4.17 on p. 37 (thesis ref. [152]), applied in the frame of the squeeze velocity (section 10) | 4 |
| Asperity contact (Greenwood-Williamson) | Thesis eqs. 2.13 to 2.16, 4.11, 4.12 | 4 |
| Contact friction (Coulomb, optional) | Derived on the contact theory page | 4 |
| Symmetric rigid rotor, unbalance, gravity | Thesis ch. 6.1, 2014 equations | 2 |
| Misaligned rigid rotor | Newton-Euler equations, derived on its theory page; compared with Boyaci (2011) and the 2014 equations | 5 |
| Finite bearing, Galerkin method | Thesis sec. 4.3, eqs. 4.24 to 4.33 | 6 |

Out of scope:

- **Porous bearings.** The Galerkin model is used with Ψ = 0 and without the
  radial term `A_nm`, which the thesis gives as the solid-bearing case.
- **Rough-surface flow factors** (Patir and Cheng, thesis sec. 4.3.2).
  Roughness enters only through the contact model.
- **Bulk contact beyond zero film thickness** (for example Hertzian). The
  Greenwood-Williamson asperity contact is enough for now.

## 3. Reference material in `archive/`

`archive/` is git-ignored and read-only. Nothing in the new code may depend
on it at run time; tests use compact data extracted from it (section 9).

| What | Where in `archive/` | Use | Needed until |
|---|---|---|---|
| Numerical pressure integration | `legacy_matlab/integrate_simpson/` | Independent force check | Phase 6 |

The primary source for the theory pages, the thesis, is published and
therefore cited by its link (see Sources), not as archive material.

### References to `archive/` are temporary

Readers cannot open `archive/`, so references to it are useful only while the
2014 behavior is being reproduced. Published pages in `docs/` never refer to
it. Everywhere else:

- When the new code reproduces the behavior of a file, and at the latest at
  the end of the phase in the last column above, remove its row and all
  references to it. What must remain (equations, reference data) then lives in
  `docs/theory/` and `tests/reference/`.
- After phase 6, remove what is left: this section, the lines on `archive/` in
  `CLAUDE.md`, the project skills, `.gitignore` and `pyproject.toml`. `git grep -n -e archive -e legacy` finds them.

### Findings to design around

From compiling the legacy header and reading the 2014 results:

1. **The legacy Jacobian is correct** (finite-difference check to about 3e-6),
   so it can serve as a test oracle.
2. **Singular states are mishandled:** NaN force at zero squeeze velocity, and
   a wrong zero force at zero eccentricity.
3. **The near-wall clamp is inconsistent:** above eccentricity 0.99999 the
   force is frozen while the Jacobian stays near 1e15.
4. **Many 2014 points are unphysical.** Every case with a = 0 or 0.1 has points
   above eccentricity 0.999, and every a = 0.1 case ends without convergence.
   The contact model (section 5) addresses this.
5. **`dfdp` holds only the speed column.** Continuing in unbalance or load with
   `JAC=1`, which the plan relies on, therefore needs new derivatives.
6. **Stale inputs went unnoticed:** the stored start solution and
   `parameters.txt` next to it belonged to different loads.
7. **Force scaling differs between sources** (a factor 3 in F0 in a 2009
   script). The thesis convention is used throughout:
   F* = (c/R)² F / (η Ω0 L D), with the factor 3 inside the force integral
   (thesis eq. 4.10). The theory page on scaling fixes it before any model.
8. **`kappa = R/L = 1/2` means L/D = 1,** where short-bearing theory is
   doubtful. The long and hybrid models make that model error visible.
9. **The 2014 misaligned rotor has a wrong unbalance.** Its state-space form
   exchanges sine and cosine in the unbalance of the conical motion, unlike its own
   equations of motion. That part of the unbalance then rotates backward. With
   this corrected, right-hand side and Jacobian agree with the new model in
   random states to rounding error. The 2014 results are therefore valid only
   without unbalance and for equal phases (`alpha2=0.0`); the 48 cases with
   another phase are not reproduced, and should not be used.

## 4. Continuation engine: AUTO-07p

**Decided.** AUTO-07p handles Hopf, fold, period-doubling and torus detection,
branch switching, and two-parameter continuation. The 2014 sweep took about
6 minutes, so AUTO is not the bottleneck.

### How C++ models plug into AUTO

AUTO's own Python runner only builds `.f90`, `.f` or `.c` files. AUTO's Python
package is not needed; the new setup uses AUTO's file interface directly:

1. **Build.** CMake downloads AUTO at a pinned commit (checksum verified)
   and compiles its Fortran sources into a static library
   (`cmake/Auto07p.cmake`), without AUTO's configure script. All models are listed
   in `cpp/include/autowhirl/models.hpp`. `cpp/auto/model.cpp` is compiled once
   per model and defines AUTO's table of user functions (`func`, `stpnt`, `bcnd`,
   `icnd`, `fopt`, `pvls`) with `AUTOWHIRL_AUTO_MODEL(Model)`
   (`cpp/include/autowhirl/auto/interface.hpp`).
   The result is one executable per model, `build/release/bin/auto-<model>`.
2. **Run.** Python creates a fresh work directory per run, writes the constants
   (`fort.2`) and the start or restart solution (`fort.3`), starts the
   executable, and reads `fort.7`, `fort.8` and `fort.9` (branch, solutions,
   diagnostics) back into Python objects.
3. **No files read inside C++.** Parameters reach the model through AUTO's
   `PAR` array only, which avoids the stale inputs of finding 6.

Verified in phase 0:

- `fort.2` accepts the `key = value` constants format directly.
- With `IRS=0`, AUTO calls `stpnt` first and then applies `PAR` and `U` from
  the constants. Python can therefore set every parameter and start value;
  `stpnt` only supplies defaults.

### Start solutions without time integration

The 2014 setup integrated 2,000 to 10,000 time units to find a start orbit.
Instead:

1. **Equilibrium.** Solve the static equilibrium with Newton in Python, using
   the C++ force through the pybind11 module.
2. **Exact periodic start.** At zero unbalance, that equilibrium together with
   the oscillator's unit circle is an exact periodic orbit with period 2π/ω.
   Python writes it to a file that AUTO reads (`dat`, `IRS = 0`).
3. **Reach the target.** Continue in unbalance up to the target value at
   fixed speed, then continue in speed.

Time integration is not used to find periodic motions. Phase 7 adds it for the
motions that AUTO cannot follow (section 9).

## 5. C++ model core

Header-only C++26 under `cpp/include/autowhirl/`.

- **Separate bearings and rotors.** A bearing maps journal state and speed to
  a force. A rotor model assembles the equations of motion from one or more
  bearings. Both are template parameters: no virtual calls, no heap
  allocation in the right-hand side.
- **Bearing force = hydrodynamic + contact.** The contact model is a separate
  template parameter, so every bearing type can be combined with "no contact"
  or with Greenwood-Williamson contact.
- **Compile-time kernels with analytical derivatives** for every bearing,
  contact and rotor model (below).
- **Generic scalar type.** The force code is written for a scalar type `T`.
  A small forward-mode dual-number type checks the analytical derivatives
  independently in the tests; it is not used in production runs.
- **Short-bearing kernel.** Implement the form on the
  [theory page](../docs/theory/bearings/short.md): a frame along the pure
  squeeze velocity and one function I(ε_n, ε_t), whose derivatives give the
  force and its Jacobian. It has no sign branch and no singularity at zero
  eccentricity; the page gives the value at zero squeeze velocity and the
  series for a journal that moves away from the wall. A Python version agrees
  with the legacy force to 2e-12 and with its Jacobian to 3e-11 (relative).
- **Two consumers of the same headers:** the AUTO executables, and a pybind11
  module for start solutions, tests, time integration and plotting orbits.

### Modern C++

The models use C++26 as implemented by GCC 16 (section 6). Prefer a language
feature over hand-written template machinery wherever it makes the code
shorter or clearer:

| Feature | Use here |
|---|---|
| Expansion statements (`template for`) | Unroll assembly, elimination and quadrature as an ordinary-looking loop, instead of `index_sequence` helpers and recursive templates |
| `if constexpr`, `consteval`, `constexpr` math functions | Leave out terms that are known to be zero; compute coefficients, sparsity patterns and quadrature nodes during compilation |
| Reflection (`<meta>`) | Take state and parameter names, their order and their number from one struct, for AUTO's `PAR` and `U` arrays and for the pybind11 module |
| Packs in structured bindings, pack indexing | Work with states and coefficients without tuple helpers |
| Concepts, explicit object parameters (`this auto`) | State what a bearing, contact or rotor type must provide; static polymorphism without CRTP |
| `std::mdspan` with `m[i, j]` | Matrices such as `dfdu` and `dfdp`, with AUTO's column-major layout |
| `std::simd` | Candidate for the contact quadrature; use it only if measurement shows a gain |

- **Reflection needs `-freflection`** in GCC 16. It is set on `autowhirl_core`,
  so every consumer of the headers gets it.
- **No contracts in kernels.** They add branches and calls to the
  straight-line code. Check preconditions in Python and in the tests.
- **GCC support for C++26 is still experimental** and may change between major
  versions. The compiler is pinned, so an upgrade is a deliberate step that
  must pass `mise run check` and the kernel benchmarks.

### Compile-time kernels and analytical derivatives

This holds for all bearing models: short, long, hybrid, contact and Galerkin.
A kernel is the complete calculation from journal state and parameters to
force **and** derivatives, not only the assembly of the equations.

**Generated at compile time**

- **The whole calculation.** Template metaprogramming generates every step:
  coefficients, assembly, solution of the linear systems, pressure
  boundaries, force integration and all derivatives. The result is
  straight-line code with a fixed sequence of operations: no run-time loops,
  index calculations, heap allocation or library calls other than elementary
  functions such as `sqrt` and `atan2`.
- **Optimized during compilation.** Everything that does not depend on the
  state is a `constexpr` value: integrals of the basis functions, sparsity
  patterns, quadrature nodes and weights. Terms that are known to be zero
  are never generated, factors of one disappear, and common subexpressions
  are calculated once.
- **Force and derivatives in one kernel,** so they share subexpressions and
  factorizations. A force-only variant serves the calls in which AUTO does
  not ask for derivatives (`ijac = 0`).
- **Compiler settings are part of the design.** Measure `-O2`, `-O3`, FMA and
  vectorization (`-march=x86-64-v3`, which needs a CPU check or a fallback).
  For the short bearing only FMA helps, and only in the series (30%), so the
  build keeps plain `-O3` ([notes](notes/kernels.md)).
  Do not use `-ffast-math`: it may reorder operations that were ordered for
  accuracy, and it breaks the handling of singular states.

**Analytical derivatives**

- **All of them:** `dfdu` (displacements and velocities) and every `dfdp`
  column that a study can continue in: speed, unbalance, load, friction and
  contact parameters. This fixes finding 5. The rotor model combines the
  bearing derivatives with the chain rule. The same kernels give the
  stiffness and damping coefficients.
- **Derivatives of the implemented force,** including its approximations (the
  erf fit, the quadrature rule, the truncated Galerkin series). Newton's
  method then sees a Jacobian that is consistent with the residual.
- **Passed to AUTO with `JAC=1`.** With `JAC=0`, AUTO uses finite differences
  with a relative step of 1e-7. On fold, period-doubling and torus curves it
  takes differences of a function that already contains `dfdu`, so these
  become differences of differences and few correct digits remain. Analytical
  derivatives remove the inner difference; the outer one stays in AUTO.

**Numerical stability**

Unrolling makes the code faster but does not change rounding by itself. The
accuracy comes from the formulas, so each theory page states:

- a form without cancellation, for example (1 − ε)(1 + ε) for 1 − ε², and
  without division by ε near the center;
- the limits of the force **and** its derivatives in singular states (zero
  eccentricity, zero squeeze velocity), with a series where the closed form
  loses digits;
- where a derivative is discontinuous, if anywhere, and which value is used.

**Checks for every kernel**

- Derivatives agree with dual numbers to near rounding error. The high-precision
  reference below is the second, independent check. The short bearing is also
  compared with the legacy Jacobian.
- Force and derivatives agree with a high-precision reference over the whole
  range, including close to the singular states and to the wall.
- A test inspects the compiled kernel (`tests/test_kernels.py`): no loops, and no
  calls except the allowed elementary functions.
- Benchmarks record the time for the force alone and for force plus
  derivatives, compared with a plain loop version of the same equations.
  They also record compile time and code size, because full unrolling can
  become slower once the code no longer fits the instruction cache.

### Asperity contact

Greenwood-Williamson contact keeps the journal inside the bearing and sets in
before the wall, depending on the surface roughness:

- **Contact pressure** in thesis scaling: p_e* = c_GW F_n(h(θ) c/σ_e), with
  h(θ) = 1 + ε cos θ, n = 3/2 for smooth-rough and n = 5/2 for rough-rough
  contact, and c_GW from eq. 4.12 (asperity density, radius and height
  spread, composite modulus). The models use n = 3/2.
- **Smooth everywhere.** F_n uses the erf approximation of eq. 2.16, which is
  valid for any film thickness. The force has continuous derivatives, so AUTO
  can continue straight through the onset of contact, without a switch or a
  clamp.
- **Onset depends on the configuration.** Contact becomes noticeable at a
  minimum film thickness of a few σ_e, that is from ε ≈ 1 − k σ_e / c with k of
  about 3 to 4. With the thesis value c/σ_e = 50 that is about 0.92 to 0.94.
- **Force.** For an aligned journal the contact pressure is symmetric about
  the minimum film, so the force acts along the eccentricity direction only.
  It is a one-dimensional integral over θ (eq. 4.11) without a closed form,
  computed with a fixed quadrature rule that is unrolled at compile time. Its
  derivatives are calculated analytically at the same nodes. The number of
  points was chosen by measurement against a high-accuracy reference, because the
  integrand narrows as σ_e/c gets small.
- **Stop condition.** An eccentricity limit via a `pvls` measure and `UZSTOP`
  is only a safety stop (0.99 in the study files, 0.999 with contact); the contact
  force is what keeps the solution physical.
- **Friction along the bearing surface (optional, configurable).** Coulomb
  friction μ·p_e* acts tangentially wherever asperities touch, against the
  rotation. It can drive backward whirl when the journal rubs.
  - The whirl velocity is left out of the sliding velocity (section 10). The
    friction force is then the contact force, turned by a quarter and multiplied
    by μ, and needs no regularization.
  - Configuration: the friction coefficient μ is an AUTO parameter, so it can
    also be a continuation parameter; μ = 0 switches friction off.
  - The friction moment on the rotor is not used, because the speed is
    prescribed.

### Galerkin bearing (phase 6)

From thesis sec. 4.3, for the solid bearing (Ψ = 0, no `A_nm`):

- **Aligned journal (eq. 4.31).** For each axial mode j = 1..M there are two
  linear systems of size N+1, for the sine coefficients a_nj and the cosine
  coefficients b_nj. The matrices are symmetric positive definite with only
  three nonzero diagonals on each side of the main diagonal.
- **One kernel, fully unrolled.** N and M are compile-time constants. The
  kernel follows the rules above from the journal state to the force and its
  Jacobian:
  1. **Assembly.** The integrals of the basis functions are known in closed
     form, so the matrix entries are fixed polynomials in ε with `constexpr`
     coefficients. Only nonzero entries of the band are generated.
  2. **Factorization and solution.** Positive definite matrices need no
     pivoting, so the operation sequence is known at compile time. A banded
     LDLᵀ (Cholesky without square roots) and both substitutions are generated
     as straight-line code. A nonpositive pivot (possible only for ε ≥ 1) is
     reported, not hidden.
  3. **Pressure boundaries.** Preferably solved analytically (side note
     below). Otherwise the zeros of the pressure come from Newton's method
     with the analytical pressure derivative and a good start value. The
     number of steps is fixed at compile time and chosen by measurement; the
     remaining residual is checked.
  4. **Force.** The pressure series is integrated in closed form between the
     boundaries, with sin(nθ) and cos(nθ) from unrolled recurrences.
- **Analytical Jacobian.** Differentiate the linear systems (thesis
  eq. 4.42): F ∂a = ∂c − (∂F) a. This reuses the factorization of step 2, so
  each derivative costs only a substitution. The solution is linear in speed
  and squeeze velocities, which makes those derivatives cheaper still. The
  theory page compares this with the adjoint form, which needs one extra
  solution per force component instead of one per variable, and picks the
  one with the fewest operations. The boundary terms in eqs. 4.40 and 4.41
  vanish where the pressure is zero.
- **To settle on the theory page: pressure boundaries.** The thesis takes them
  as independent of the axial coordinate for an aligned journal. With
  squeeze motion and M > 1 the axial modes generally have different zeros, so
  this looks like an approximation. Derive it, measure its effect, and keep
  force and Jacobian consistent with the choice.
- **Side note: analytical pressure boundaries.** Investigate this before
  building the iteration of step 3. A direct solution has no start value, no
  convergence test and a fixed cost, so it could be faster and more robust.
  - The short and long bearing already have closed-form boundaries (thesis
    sec. 4.2), so their kernels need no iteration.
  - For the Galerkin bearing, the pressure at one axial position is a
    trigonometric polynomial of degree N in θ. In steady state only sine
    terms remain, so θ = 0 and θ = π are exact zeros.
  - With squeeze motion the zeros are the roots of an ordinary polynomial of
    degree 2N. A general formula exists only up to degree 4 (N ≤ 2), so look
    for extra structure: the sine and cosine parts are each fixed functions
    of θ and ε, scaled by the wedge and the squeeze term.
  - If no exact solution exists, use a direct approximation: the closed-form
    short- or long-bearing boundary as start value, followed by a fixed
    number of unrolled correction steps.
  - Compare the options on accuracy, time and robustness, especially near the
    wall, where a truncated series can have extra zeros. An approximate
    boundary has little effect on the force: the pressure is zero there, so
    the force error is of second order in the boundary error.
- **Misaligned journal (eq. 4.33)** couples the systems into one of size
  2NM. It follows after the aligned case, with the same approach: the
  elimination order and the fill-in are determined at compile time, and the
  number of axial strips for the pressure boundaries is fixed. If measurement
  shows that full unrolling is slower at this size, unroll in blocks and
  record that decision here.
- **Validation:** limits against the short and long bearing for small and
  large L/D, thesis figures in sec. 5.1 and 5.3, and numerical pressure
  integration.

### Speed and accuracy

In order of expected benefit:

1. **Two-parameter curves** of fold, period-doubling and torus points replace
   most of the 61-case grid.
2. **Parallel runs,** one process and work directory each (4 cores here).
3. **Exact start solutions** instead of long transients (section 4).
4. **Four states for balanced cases.** The oscillator is not needed there, and
   without it AUTO reports the correct stability (section 8).
5. **Contact instead of hundreds of points against the wall.**
6. **Faster force evaluation:** matters little for analytical bearings, a lot
   for the Galerkin bearing.

Choose `NTST`, the tolerances, the contact quadrature and the Galerkin sizes
N and M by measurement: start from a tight reference and relax the settings
until a bifurcation speed shifts by more than 0.1 %.

## 6. Toolchain and project bootstrap

[Setup](../docs/development/setup.md) describes the installation, the
[tasks](../docs/tasks.md), the
[git hooks](../docs/development/setup.md#commits-and-git-hooks),
[releases](../docs/development/setup.md#releases) and
[CI](../docs/development/setup.md#continuous-integration). This section holds
only the choices behind them and what is still planned.

Developed on Debian 13; Ubuntu and other Debian derivatives are expected to
work. arm64 is not tested. mise is the single entry point and the only tool
installed by hand; it pins every tool, including the compilers, with checksums
for `linux-x64` only.

| Area | Tool |
|---|---|
| Tool versions, checksums and tasks | mise (`mise.toml`, `mise.lock`) |
| C++ and Fortran compilers | GCC 16.2 from conda-forge via mise (below) |
| Python environment and dependencies | uv, `pyproject.toml` with dependency groups (`dev`, `docs`) |
| Python build backend | scikit-build-core, driving CMake for the pybind11 module |
| Python | CPython 3.15 (installed by uv) |
| Python lint, format, types | ruff (single quotes, 80 columns; PEP 8, Google docstrings, pyupgrade and more), ty |
| Tests | pytest; Catch2 for C++, run by CTest and with sanitizers (below) |
| C++ build | CMake (`CMakeLists.txt`) and Ninja, C++26 |
| C++ format | clang-format (LLVM style), from the uv `dev` group |
| Workflow and shell script lint | arbitre and shellcheck, via mise |
| Git hooks | pre-commit (`.pre-commit-config.yaml`), from the uv `dev` group |
| Releases | git-cliff (`cliff.toml`) and gh, via mise |
| Docs | Zensical (`zensical.toml`), MathJax via arithmatex, mkdocstrings for the Python API; from the uv `docs` group |

CMake downloads AUTO's source as an archive, so git is not needed for it.

**Version policy.** Use the newest stable release of every tool that works
with the others, and the newest language standard it supports. Checked on
2026-12-26: every tool is at its latest release, except Zensical (0.1.7, patch
update 0.1.8 available). `mise outdated --bump` and
`uv tree --outdated --all-groups` show what can be updated.

arbitre lints the workflows with its default rules, which require a timeout for
every job and actions pinned to a commit. `arbitre update --apply` moves the pins.

### Compilers: GCC 16 through mise

AUTO needs gfortran, and the executables link C++ and Fortran code, so the
C++ compiler and the Fortran runtime must come from the same GCC release.
conda-forge provides both. mise installs its packages itself (`conda:gxx` and
`conda:gfortran`, with `CXX=g++` and `FC=gfortran`), with checksums in
`mise.lock`. The conda program and conda environments are not used, and Python
and its packages still come from uv.

GCC 16 is needed for expansion statements, reflection, packs in structured
bindings, `<mdspan>` and `<simd>`.

Consequences and limits:

- **Same version for both packages.** They share one C++ and Fortran runtime,
  so upgrade them together.
- **Separate install directories.** With CMake's own search paths, g++ would
  find the `libm` of the gfortran package and fail to link.
  `cmake/Auto07p.cmake` therefore links `libgfortran.a` and `libquadmath.a` by
  their full path.
- **No C compiler.** mise puts only `g++` and `gfortran` on `PATH`; the build
  has no C sources.
- **Disk space.** Each of the two packages carries a complete GCC, which also
  makes the CI cache larger.
- **Runtime libraries.** The AUTO executables and the pybind11 module link the
  C++ and Fortran runtime statically. Verified with `ldd` for GCC 16: they need
  only the system's `libc` and `libm` (glibc 2.34 or newer), so they run
  without mise on the path and do not clash with the libraries loaded by
  Python.
- **What the host still provides.** A few Debian packages that belong to the
  operating system, not to the project:
  - `mise` itself, from its apt repository;
  - the X11/OpenGL libraries the Qt wheels behind mlpyqtgraph load at run
    time. Studies and examples always plot, so most are required, also in
    CI; `libxkbcommon-x11-0` and `libxcb-cursor0` only for plots on screen.

  `mise run doctor` checks the Qt libraries with `dpkg` and prints the
  `apt install` line for whatever is missing, without running `sudo` itself.
  `libc6-dev` is not needed: this GCC brings its own C library headers and
  start-up files. Verified by building with those of the system hidden.
- **Fallback.** If conda-forge or mise's conda backend stops working for this,
  xPack GCC could provide the same compiler once it releases GCC 16. Its
  latest version, 15.2, has none of the features above.

### C++ tests and safety

- **Catch2** instead of GoogleTest, doctest or boost-ext/ut (compared on
  2026-12-26 with GCC 16): matchers for relative, absolute and ULP tolerances,
  failure messages with all digits, and benchmarks for the kernels. The strong
  point of GoogleTest, mocking, is not needed here. Catch2 takes about 70 s to
  build once; CI caches the build.
- **Checks in every build:** strict warnings as errors, and bounds checks in
  the standard library (`_GLIBCXX_ASSERTIONS`). The checks cost nothing
  measurable in the `ab` model. Kernels use fixed-size spans with constant
  indices, for which the compiler removes them.
- **`mise run test:sanitize`** runs the C++ tests with AddressSanitizer, UBSan
  and `-fanalyzer`. ThreadSanitizer follows if threads are ever used.
- **Not used:** clang-tidy and cppcheck cannot parse reflection. FuzzTest needs
  Clang, and the kernels take no untrusted input; tests over a fixed grid of
  states, including the singular ones, take its place.

### Tasks, hooks and releases

People type these tasks, so their names are short and follow one pattern. The
published overview is [Tasks](../docs/tasks.md): a new task or option is finished
only when it is listed there. A test checks this for the tasks.

- **`example`** runs only the AUTO demo `ab`.
- **One task per rotor-bearing model,** named `<rotor>:<bearing>`:

  | Bearing | Symmetric rotor `sym` | Misaligned rotor `mis` |
  |---|---|---|
  | Short | `sym:short` (phase 2) | `mis:short` (phase 5) |
  | Long | `sym:long` (phase 4) | `mis:long` (phase 5) |
  | Hybrid | `sym:hybrid` (phase 4) | `mis:hybrid` (phase 5) |
  | Galerkin | `sym:galerkin` (phase 6) | `mis:galerkin` (phase 6) |

- **Options instead of more tasks.** All model tasks share the same options,
  each added in the phase that needs it. Without options a task runs the Hopf
  study of its model, which is quick enough for `check` and CI.

  | Option | Effect | Phase |
  |---|---|---|
  | `--show` | Open the plots in a window | 2 |
  | `--load`, `--kappa` | Choose the load and the slenderness | 2 |
  | `--unbalance` | Run the case with this unbalance | 3 |
  | `--sweep` | Run all cases of the model and plot the overview grid | 3 |
  | `--contact`, `--friction` | Add asperity contact, without or with friction | 4 |
  | `--map` | Follow the bifurcations of one load in speed and unbalance, for the stability map | 4 |
  | `--phase` | Choose the angle between the unbalances at both bearings (`mis` only). It replaces the planned `--tilt`: the tilt is a result, not an input | 5 |
  | `--integrate` | Add the quasi-periodic and chaotic motions by time integration, with `--unbalance` or `--sweep` | 7 |

- **`accuracy`** runs the settings study, and **`test:sweep`** compares all 61
  cases of the symmetric and 12 of the misaligned rotor with 2014. They take about two and
  five minutes and are not part of `check`; its
  tests cover the trial cases.
- **`bench`** runs the kernel benchmarks (section 5). It is not part of `check`,
  because timings on a shared CI machine are not reliable.
- **Plots** are always saved and opened only with `--show`, so every task that
  makes them runs in CI.
- **Progress.** A single case shows its points while AUTO calculates, read from
  `fort.7`. A sweep reports each finished case. `PYTHONUNBUFFERED` in `mise.toml`
  is needed for this, because mise reads the output through a pipe.
- **Rebuild only what changed.** `example` and the model tasks build the models
  and the Python module, not the C++ tests with Catch2. `configure` runs CMake
  in the real path of the checkout, because another path through a symbolic
  link would rebuild everything. No compiler cache: ccache does not support
  Fortran, and with the above only a first build or a compiler upgrade would
  gain from it.
- **Git hooks** run only quick checks, with the linter versions of
  `mise run lint`. Tests are too slow for a hook; they run in CI on pull
  requests. The commit message check is there because the release tooling
  depends on it.
- **Releases** use git-cliff and gh instead of semantic-release as in
  cubinterpp: same result without Node.js, and pinned by mise. The notes use
  git-cliff's "styled and scoped" format. Nothing is committed back to `main`.

## 7. Documentation

Zensical builds the site from `docs/`, configured in `zensical.toml`.
Equations are written in LaTeX and rendered with MathJax; each one has a label
that code comments and tests cite. `docs/` holds only the published
documentation; planning material lives in `dev/` (section 8), so it never ends
up on the site.

    docs/
      index.md               overview, quick start (mise install, mise run example)
      tasks.md               all tasks with their options, output and results
      theory/
        scaling.md           dimensionless quantities, the single convention
        reynolds.md          Reynolds equation, film thickness, cavitation (Gümbel)
        bearings/
          short.md           Ocvirk solution, impedance form, singular limits
          long.md            Sommerfeld solution, Gross boundary condition
          hybrid.md          finite bearing, van de Vrande combination
          contact.md         Greenwood-Williamson, erf approximation, contact
                             force, optional Coulomb friction
          galerkin.md        phase 6: finite bearing; ansatz, weighted residual,
                             eq. 4.31 system
        rotors/
          symmetric.md       equations of motion, unbalance forcing, AUTO form
          misaligned.md      two journals, cylindrical and conical motion
      results/
        index.md             table of rotor and bearing, how to reproduce a result
                             and read the diagrams
        symmetric/           one page per bearing: short.md, long.md, hybrid.md,
                             galerkin.md (phase 6); comparison.md compares them
        misaligned/          the same
      numerics/
        auto/                AUTO-07p integration:
          index.md           flow of a run, terms, build
          files.md           fort.* files and their columns
          point-types.md     type codes
          constants.md       all constants with defaults
          checking.md        judging a result
          demo.md            the "ab" toolchain check
        accuracy.md          settings study results
        derivatives.md       dual numbers and how they check the derivatives
        integration.md       phase 7: time integration, sections, Lyapunov
                             exponent
      api/                   generated from docstrings by mkdocstrings
      development/           contributor guide: conventions, adding a model

**Theory and results are separate.** Theory belongs to one rotor or one bearing and
is valid in every combination, whereas a result always needs both. Theory pages
therefore hold only what follows from the equations without AUTO, and each
combination `<rotor>:<bearing>` has its own results page. Pages exist only once
they have content. In the navigation, the hybrid and Galerkin bearings are grouped
as finite bearings. Contact is an option of a study and thus a section on each
results page.

**Rule for results:** whatever produces results shows and discusses them in
`docs/results/`; results about the method, such as the settings study and the AUTO
demo, stay in `docs/numerics/`. Every result states the `mise run` command that
reproduces it, and where to find its numbers and diagram. `mise run docs:figures`
updates the diagrams from the code; they are committed, because studies will take
too long to run in every docs build. The `documentation` skill lists what a
results page contains.

**Rule for every model:** its theory page states the equations, their
analytical derivatives, scaling, assumptions, limits (for example ε → 0, zero
squeeze velocity, L/D → 0 or ∞), numerically stable forms and the checks that
will validate it. The page is reviewed before the C++ code is written. Where a
source has an error, the page says so (for example, eq. 4.23 in the thesis has
the wrong overall sign). Known errors in the thesis are listed in
`.claude/skills/documentation/thesis-errata.md`.

**Rule for theory:** every page is checked against the literature, not only
against the thesis: its sources, and publications that cite them, above all the
theses of van de Vrande and van Buuren. `tests/test_theory.py` repeats the
comparison with published values and with the tables on the pages. The
procedure and the list of sources are in the `documentation` skill.

## 8. Repository layout

[Setup](../docs/development/setup.md#layout) lists the published
directories. In addition, or still planned:

    cpp/include/autowhirl/  bearings/, contact/, rotors/,
                            integrate.hpp (phase 7),
                            linalg/ (compile-time solvers), dual.hpp
    tests/reference/        compact 2014 data
    studies/                one TOML study file per model task, and the
                            settings study
    .github/                CI workflow and its mise setup action
    tools/                  doctor.sh, benchmarks, release and commit checks
    dev/                    internal planning, not published: this plan,
                            specs/ (design specs), notes/ (investigations,
                            benchmarks, decisions)
    .claude/skills/         project skills for Claude Code (only location
                            Claude Code loads them from)
    CLAUDE.md               instructions for Claude Code, loaded every session
    archive/                legacy material, ignored by git

### Python package

| Module | Job |
|---|---|
| `auto/constants.py` | AUTO constants as a validated pydantic model; writes `fort.2` |
| `auto/files.py` | Read and write AUTO solution and branch files (`fort.3`, `fort.7`, `fort.8`, `fort.9`, and the legacy `b.*`, `s.*`, `d.*`) |
| `auto/runner.py` | Work directory, executable, timeout, logs, and a function to watch the branch during the run |
| `models.py` | Model registry: executable name, title, number of journals, parameter names, and the quantities of the bifurcation diagram |
| `modes.py` | Cylindrical and conical motion: conical share at a Hopf point |
| `start.py` | Static equilibrium and exact periodic start |
| `study.py` | Continuation recipes (Hopf, periodic orbits, period-doubling cascade) from a TOML study file; the settings are chosen in `docs/numerics/accuracy.md` |
| `curves.py` | Two-parameter curves and stability maps |
| `integration.py` | Phase 7: time integration where no periodic motion is stable, and the type of the motion |
| `branch.py` | `Branch` and `Point` objects: data, stability, bifurcation labels, multipliers |
| `plotting.py` | The preconfigured plots (below) with mlpyqtgraph: on screen or saved to file |
| `cli.py` | `autowhirl run studies/x.toml` runs and plots, also behind the model tasks (section 6); `autowhirl plot <result>` plots a stored result again |

Every result directory stores the study file, the exact constants, the model
build hash and the git revision, plus its plots.

### Preconfigured plots

Every recipe has a default set of plots, so a study file needs no plot
settings:

| Recipe | Default plots |
|---|---|
| Equilibria and Hopf points | Equilibrium eccentricity against speed, with stability and Hopf points |
| Periodic orbits | Bifurcation diagram: maximum eccentricity against the continuation parameter; journal orbits at the special points; Floquet multipliers with the unit circle |
| Period-doubling cascade | The same, with all branches in one diagram |
| Two-parameter curves | Stability map: fold, period-doubling, torus and Hopf curves in the parameter plane |
| Sweep over cases | Overview grid with one bifurcation diagram per case |
| Time integration (phase 7) | Points in the bifurcation diagram; sections at selected speeds |

For a rotor with two journals the diagram has a panel per bearing and one for the
conical share, the orbits become drawings of the moving rotor axis, and the sweep
gives one grid per load, in which the color shows the mode.
[The notes](notes/visualization.md) give the alternatives and the reasons.

- **One style.** Stable parts are solid and unstable parts dashed; each type
  of special point has its own marker and a legend entry. Axes carry the name
  and symbol used on the theory pages.
- **Saved, and shown on request.** `autowhirl run` saves the plots in `plots/` in
  the result directory. With `--show` it also opens them, all in one window with
  a tab per diagram, to zoom and to identify special points by pointing at
  them. Without a display `--show` only gives a warning.
- **Adjustable.** An optional `[plots]` table in the study file changes the speed
  ranges.
- **Separate from the computation.** Plots are made from the stored result
  only, so a failed or incomplete run still shows the branches it reached, and
  replotting never runs AUTO.
- **Tested.** Every recipe has a test that its default plots are created from
  a stored result. A recipe without default plots is not finished.

**2D export.** mlpyqtgraph can only export from its 3D axis, and pyqtgraph's
image exporter distorts the layout. `plotting.py` therefore puts mlpyqtgraph's
2D axis in a pyqtgraph layout and saves what Qt draws (`QWidget.grab`). This
needs no window and, with Qt's offscreen platform, no display.

## 9. Phases and validation

| Phase | Work | Done when |
|---|---|---|
| **0. Skeleton and toolchain** | `mise.toml`, uv project, CMake with AUTO at a pinned commit, Zensical site with math, git hooks, release tooling, AUTO's `ab` demo as a C++ model run from Python | Done: v0.1.0 |
| **1. Theory and reference data** | Theory pages: scaling, Reynolds, short bearing, symmetric rotor, AUTO form. Extraction script into `tests/reference/`, file readers, `Branch`, `plotting.py` with 2D export and the bifurcation diagram | Pages reviewed; 2014 diagrams redrawn from the extracted data; `mise run example` saves the diagram of the AUTO demo, also in CI. Done: pages reviewed 2026-12-27 |
| **2. Short bearing and symmetric rotor** | C++ core with the compile-time kernel approach, analytical derivatives passed to AUTO (`JAC=1`), dual numbers for the tests, pybind11 module. Hopf study in AUTO (below). Tasks `example`, `sym:short` and `bench` | Force and Jacobian match legacy; singular states correct; `dfdp` correct for speed, unbalance and load; all kernel checks (section 5) pass; the Hopf study matches the theory page and is documented. Done: implemented 2026-12-28 |
| **3. Reproduce 2014** | Start solutions, runner, study recipes with their default plots, CLI, settings study | Hopf and period-doubling speeds of the 3 trial cases match within 0.1 %, then all 61 (contact off); one command runs a case and shows its bifurcation diagram, orbits and multipliers; the sweep gives the overview grid. Done: implemented 2026-12-28; all 61 cases match within 0.002 % |
| **4. Long, hybrid, contact** | Theory pages first, including the derivatives, then the models as compile-time kernels, contact with optional friction; two-parameter curves and the stability map plot | Each model passes its limit checks and all kernel checks; the a = 0 and a = 0.1 cases continue past the 2014 failures with contact on; first stability map in (speed, unbalance) plotted by its study. Done: theory pages reviewed and models implemented 2026-12-28 |
| **5. Misaligned rotor** | Theory page, 10-state model with all bearing types and analytical derivatives | Matches the 2014 misaligned results (only those that are valid, finding 9 in section 3); derivatives match dual numbers; default plots show both bearings. Done: implemented 2026-12-28 |
| **6. Galerkin bearing** | Theory page from thesis sec. 4.3, one compile-time kernel from assembly and linear solution to force and Jacobian, aligned then misaligned | Converges to short and long limits; all kernel checks pass; reproduces thesis figures with preconfigured plots; time per evaluation of force and Jacobian measured |
| **7. Quasi-periodic and chaotic motions** | Time integration from the results of AUTO, for the speeds at which no calculated motion is stable; the motion as points in the bifurcation diagram; its type from sections and the largest Lyapunov exponent (below) | The checks below pass; the bifurcation diagrams of all models show these motions; the results pages discuss them |
| **8. Interactive views** | Link the preconfigured plots: pick a point in the diagram, see its orbit and multipliers | Usable for exploring a result |

A phase is done only when its results are in the documentation (section 7), its
known problems (below) are solved and the references to `archive/` that it no
longer needs are gone (section 3).

Hopf study for phase 2, run by `mise run sym:short`: the first use of the
analytical derivatives inside AUTO, before the 2014 cases of phase 3.

- Balanced rotor (4 states, a = 0) on short bearings with κ = 1/2 and
  `JAC = 1`, for F0 = 0.5, 1, 2, 3, 4, 5, 6, 7 and 8.
- AUTO follows the equilibria from speed 0.01 to 20 and detects the Hopf points.
  The start is the closed-form equilibrium of the short bearing; the general
  start solutions remain in phase 3.
- The Hopf speeds match the table on the
  [rotor page](../docs/theory/rotors/symmetric.md#equilibrium-and-its-stability),
  which was calculated without AUTO, to all its digits.
- Its plot, eccentricity against speed with stability and Hopf points, and a
  discussion go on the [results page](../docs/results/symmetric/short.md).

Trial cases for phase 3:

- F0 = 1, a = 0: Hopf point at speed 2.735, subcritical, fold near 2.61;
- F0 = 2, a = 0.2: period doublings at 2.396 and 3.960;
- F0 = 6, a = 0.4: period-doubling cascade.

### Quasi-periodic and chaotic motions (phase 7)

AUTO follows periodic motions only. Beyond a torus bifurcation, or in a complete
cascade of period doublings, the diagrams therefore show no stable motion. Boyaci
(2011, sec. 3.3) fills such gaps by time integration: he leaves out the transient,
draws the remaining motion as a cloud of gray points, and separates quasi-periodic from
chaotic motion by Poincaré sections and the largest Lyapunov exponent. This phase does
the same, with these choices:

- **Only the gaps.** Integrate at the speeds where AUTO has no stable motion. Elsewhere
  AUTO is faster and more accurate. Stable motions that exist next to another one are
  not searched for.
- **Start from AUTO.** Begin at the solution where stability is lost, and use the last
  state at one speed as the start of the next. Do this from both sides of a gap: where
  the two results differ, more than one stable motion exists. Boyaci's run-up from rest
  is not used, because its result depends on how fast the speed increases.
- **Own integrator in C++.** `integrate.hpp`, about 60 lines: Dormand-Prince 5(4) with
  adaptive steps on `std::array`, inlined with the model, without heap allocation. A
  step ends exactly at each revolution, and a step whose error is not a number is
  rejected and repeated with a smaller one. One pybind11 function integrates a model over
  a number of revolutions and returns, for each, the state and the measures of the
  diagram, and at the end the Lyapunov exponent. Ascent, Boost.Odeint, SUNDIALS and SciPy
  were considered ([notes](notes/integrators.md)); no new dependency is needed.
- **Points in the diagram.** Each point is the largest eccentricity ratio of one
  revolution, behind the curves of AUTO and in the same panels. A motion of period 2 thus
  gives two points, and the upper one lies on the curve of AUTO. Quasi-periodic motion
  is light gray and chaotic motion dark gray. For two journals the conical share is
  calculated over the same time.
- **Sections.** One point per revolution, at the same angle of the unbalance:
  separate points mean a periodic, a closed curve a quasi-periodic and a scattered set
  a chaotic motion.
- **Lyapunov exponent.** The largest one, from the analytical derivatives, without the two
  oscillator states that represent the unbalance. It is negative for a periodic, zero for a
  quasi-periodic and positive for a chaotic motion. Its limits follow from a study of
  the integration time, like the settings of AUTO.
- **Not included:** waterfall diagrams of a run-up, and continuation of quasi-periodic
  motions.
- **Limits to document.** Without contact the motion can run against the wall;
  the calculation then stops at the largest eccentricity ratio of the study. A long
  transient can look like a chaotic motion.

Work order: method page `docs/numerics/integration.md`, `integrate.hpp` with its tests,
`integration.py`, plots, then the results pages.

Checks:

- on both sides of selected bifurcations the integrated motion agrees with the
  stability that AUTO reports, and a stable motion with its eccentricity ratio;
- the exponent of a standard system agrees with its published value;
- F0 = 6, a = 0.4: chaotic motion between the ends of the cascade that the
  [results page](../docs/results/symmetric/short.md#cascade-of-period-doublings)
  estimates at speeds 4.33 and 6.06. Periodic windows can lie in between;
- a tenth of the tolerance and twice the time give the same type of motion;
- the integrator converges with its order, agrees with SciPy (which stays a dependency
  of the tests only) and stops at the wall instead of passing it.

A trial on 2026-12-28 with short bearings, 500 revolutions per speed and SciPy's LSODA
took 1 to 2 seconds per speed:

| Case | Speed | Integration | AUTO |
|---|---|---|---|
| F0 = 6, a = 0.4 | 3.5, 4.1, 6.5 | Period 2, 4, 4 | The same |
| F0 = 6, a = 0.4 | 4.4, 5.0, 5.8 | Not periodic | Between the ends of the cascade |
| F0 = 1, a = 0.3 | 10.0 | Period 1 | Torus bifurcation at 10.39 |
| F0 = 1, a = 0.3 | 12.0, 20.0 | Not periodic | No stable motion |
| F0 = 2, a = 0.2 | 20.0, 25.0 | Not periodic, eccentricity 0.82 to 0.86 | No stable motion above 13.80 |

A prototype of the C++ integrator then needed 0.05 s for 500 revolutions in such cases,
0.2 s for the misaligned rotor, and 1 to 1.5 s close to the wall with contact. A hundred
speeds take seconds instead of minutes. The Lyapunov exponent was not part of either trial
and takes additional time.

### Validation

Validation throughout:

- **Forces:** the legacy short-bearing header as oracle, finite differences,
  the classical static attitude angle, numerical pressure integration, and
  the limits stated on each theory page.
- **Bifurcations:** compact 2014 reference data (special points and sampled
  branches as CSV, well under 1 MB), extracted from `archive/` by a script.
  Points above eccentricity 0.99 are excluded from the comparison.
- **Stability:** time integration with SciPy on the pybind11 model, on both
  sides of selected bifurcations, independent of AUTO. Done over one revolution for
  a period doubling ([Accuracy](../docs/numerics/accuracy.md#independent-check-of-the-stability));
  phase 7 adds long integrations.

### Known problems

None at the moment. Points that AUTO misses, and how the studies recognize them,
are described in
[Accuracy](../docs/numerics/accuracy.md#points-that-auto-misses).

## 10. Decisions taken

| Decision | Recorded in |
|---|---|
| Models and their sources; no flow factors, porous bearings or bulk contact | Section 2 |
| AUTO-07p as continuation engine | Section 4 |
| C++26 and compile-time kernels for every bearing model, including Galerkin | Section 5 |
| Analytical derivatives; dual numbers and finite differences only check them | Section 5 |
| Greenwood-Williamson contact with optional Coulomb friction | Section 5 |
| Platform | Section 1 |
| Documentation separates theory (per component), results (per combination) and numerics | Section 7 |
| Tools, compilers, newest versions, C++ tests and checks, git hooks, releases | Section 6 |
| Short task names: `example`, and one task `<rotor>:<bearing>` per model | Section 6 |
| Preconfigured plots for every study recipe and example | Section 8 |
| Plots of a rotor with two journals | [Notes](notes/visualization.md) |
| Quasi-periodic and chaotic motions by time integration, only where AUTO finds no stable motion | Section 9 |
| Own time integrator in C++ instead of a library | [Notes](notes/integrators.md) |

Not recorded elsewhere:

- **Hybrid bearing:** short and long
  bearing are combined along and across the squeeze velocity, not along and
  across the eccentricity as in van de Vrande's eq. 4.17 and the legacy MEX code.
  Those have poles for a moving journal. For a journal at rest both agree. The C++
  models were compared with the 2014 code in 4000 random states: the hybrid
  bearing agrees within 5e-14 at rest, and the long bearing within 3e-13 in every
  state.
- **Contact friction:** the whirl
  velocity is left out of the sliding velocity, because it is smaller by a factor
  c/R. The sliding direction is then fixed, and no regularization is needed.
- **Coding standards** live in the project skills `python-standards`,
  `cpp-standards` and `testing` (`.claude/skills/`), enforced where possible by
  the tools. No custom agents: they start without the context of the session.
- **Python data** that needs validation (constants, study files, user input) uses
  pydantic; plain records and array containers use frozen dataclasses.

No questions are open. New ones go here.

## Sources

- Thesis: S.W. van Buuren, *Modeling and simulation of porous journal
  bearings in multibody systems*, KIT Scientific Publishing, 2013,
  https://publikationen.bibliothek.kit.edu/en/1000036099
- A. Boyaci, *Zum Stabilitäts- und Bifurkationsverhalten hochtouriger Rotoren in
  Gleitlagern*, KIT Scientific Publishing, 2011,
  https://publikationen.bibliothek.kit.edu/1000025224
- B.L. van de Vrande, *Nonlinear Dynamics of Elementary Rotor Systems with
  Compliant Plain Journal Bearings*, PhD thesis, TU Eindhoven, 2001,
  https://doi.org/10.6100/ir550147
- AUTO-07p: https://github.com/auto-07p/auto-07p (see
  `python/auto/runAUTO.py` for the file interface)
- C++ features by GCC version: https://gcc.gnu.org/projects/cxx-status.html
- mise's conda backend: https://mise.jdx.dev/dev-tools/backends/conda.html
- xPack GCC: https://github.com/xpack-dev-tools/gcc-xpack
- Zensical math and mkdocstrings:
  https://zensical.org/docs/compatibility/markdown/python-markdown-extensions/
  and https://zensical.org/docs/compatibility/mkdocs/plugins/
