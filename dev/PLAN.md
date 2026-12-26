# Plan: autowhirl, rotor-bearing bifurcation analysis rebuilt from scratch

Draft 13, 2026-12-26. Phase 0 is done, released as v0.1.0 (section 9).
Decisions taken are listed in section 10.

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
  equations are written down in the documentation (section 7). Code and tests
  refer to those equations by label.
- **One command per task.** mise bootstraps the toolchain and runs every task:
  build, test, lint, docs and examples (section 6).
- **Every analysis ends in plots.** Each study and example comes with
  preconfigured plots, such as its bifurcation diagram, and shows them without
  any plotting code from the user (section 8).
- **Debian-based Linux only** (Debian, Ubuntu and derivatives), x86-64.
  macOS and Windows are not supported; nothing in the code, build or docs
  accounts for them.

Done means: the 2014 cases are reproduced and plotted by one command, the
analytical bearing models (short, long, hybrid) with asperity contact are
available for any rotor model, and a new model only needs a theory page, a C++
model file and a registry entry that names its states, parameters and default
plot quantities.

## 2. Model scope

| Model | Source of the equations | Phase |
|---|---|---|
| Short bearing (Ocvirk) | Thesis eq. 4.22, corrected (see the errata, section 7); impedance form after van de Vrande | 2 |
| Long bearing (Sommerfeld, Gross boundary condition) | Thesis eq. 4.23, corrected (see the errata, section 7) | 4 |
| Hybrid short + long bearing | van de Vrande (2001), eq. 4.17 on p. 37 (thesis ref. [152]) | 4 |
| Asperity contact (Greenwood-Williamson) | Thesis eqs. 2.13 to 2.16, 4.11, 4.12 | 4 |
| Contact friction (Coulomb, optional) | Derived on the contact theory page | 4 |
| Symmetric rigid rotor, unbalance, gravity | Thesis ch. 6.1, 2014 equations | 2 |
| Misaligned rigid rotor | `archive/impedance/misalign/doc/documentation.tex` | 5 |
| Finite bearing, Galerkin method | Thesis sec. 4.3, eqs. 4.24 to 4.33 | 6 |

Out of scope:

- **Porous bearings.** The Galerkin model is used with Ψ = 0 and without the
  radial term `A_nm`, which the thesis gives as the solid-bearing case.
- **Rough-surface flow factors** (Patir and Cheng, thesis sec. 4.3.2). Not
  used in any model. Roughness enters only through the contact model.
- **Bulk contact beyond zero film thickness** (for example Hertzian). The
  Greenwood-Williamson asperity contact is enough for now.

## 3. Reference material in `archive/`

`archive/` is git-ignored and read-only. Nothing in the new code may depend
on it at run time; tests use compact data extracted from it (section 9).

| What | Where in `archive/` | Use | Needed until |
|---|---|---|---|
| Symmetric rigid rotor, short bearing, AUTO equations | `impedance/align/impedance.c`, `include/impedance.h` | Test oracle for force and Jacobian; 2014 results | Phase 3 |
| 61 result cases (F0 = 0.5 to 8, a = 0 to 0.6) | `impedance/align/results/` | Regression data | Phase 3 |
| Misaligned rotor, 10 states, with derivation | `impedance/misalign/`, `doc/documentation.tex` | Equations for phase 5, regression data | Phase 5 |
| Short, long and hybrid force (MEX) | `legacy_matlab/bifurcation_calculations/03_rigid_rotor2/analytical/impedance.c` | Cross-check for long and hybrid forces | Phase 4 |
| Result reading and plotting | `legacy_matlab/functions/auto_*.m` | Behaviour to match in Python | Phase 3 |
| Numerical pressure integration | `legacy_matlab/integrate_simpson/` | Independent force check | Phase 6 |

The primary source for the theory pages is the thesis, which is published and
therefore cited by its link (see Sources), not as archive material.

### References to `archive/` are temporary

Readers cannot open `archive/`, so references to it are useful only while the
2014 behaviour is being reproduced. Published pages in `docs/` never refer to
it. Everywhere else:

- When the new code reproduces the behaviour of a file, and at the latest at
  the end of the phase in the last column above, remove the references to that
  file and its row. What must remain (equations, reference data) then lives in
  `docs/theory/` and `tests/reference/`.
- After phase 6, remove what is left: this section, the lines on `archive/` in
  `CLAUDE.md`, both project skills, `.gitignore` and `pyproject.toml`, and
  the extraction script. `git grep -n -e archive -e legacy` finds them.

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
   `JAC=1` therefore needs new derivatives, which the plan relies on.
6. **Stale inputs went unnoticed:** the stored start solution and
   `parameters.txt` next to it belonged to different loads.
7. **Force scaling differs between sources** (a factor 3 in F0 in a 2009
   script). The thesis convention is used throughout:
   F* = (c/R)² F / (η Ω0 L D), with the factor 3 inside the force integral
   (thesis eq. 4.10). The theory page on scaling fixes it before any model.
8. **`kappa = R/L = 1/2` means L/D = 1,** where short-bearing theory is
   doubtful. The long and hybrid models make that model error visible.

## 4. Continuation engine: AUTO-07p

**Decided.** AUTO-07p handles Hopf, fold, period-doubling and torus detection,
branch switching, and two-parameter continuation. The 2014 sweep took about
6 minutes, so AUTO is not the bottleneck.

### How C++ models plug into AUTO

AUTO's own Python runner only builds `.f90`, `.f` or `.c` files, and AUTO's
Python package is not needed at all. The new setup uses AUTO's file interface
directly:

1. **Build.** CMake downloads AUTO at a pinned commit (checksum verified)
   and compiles its Fortran sources into a static library itself
   (`cmake/Auto07p.cmake`); AUTO's configure script is not used. Each model
   is a C++ file in `cpp/auto/` that defines AUTO's table of user functions
   (`func`, `stpnt`, `bcnd`, `icnd`, `fopt`, `pvls`) with
   `AUTOWHIRL_AUTO_MODEL(Model)` (`cpp/include/autowhirl/auto/interface.hpp`).
   The result is one executable per model, `build/release/bin/auto-<model>`.
2. **Run.** Python creates a fresh work directory per run and writes
   - `fort.2`: the constants,
   - `fort.3`: the start or restart solution.
   It then starts the executable and reads `fort.7`, `fort.8` and `fort.9`
   (branch, solutions, diagnostics) back into Python objects.
3. **No files read inside C++.** Parameters reach the model through AUTO's
   `PAR` array only, which avoids the stale-input problem of finding 6.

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
   Python writes it to `fort.3`.
3. **Reach the target.** Continue in unbalance up to the target value at
   fixed speed, then continue in speed.

Time integration stays only as an independent stability check (section 9).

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
  contact and rotor model (next section).
- **Generic scalar type.** The force code is written for a scalar type `T`.
  A small forward-mode dual-number type is the independent check of the
  analytical derivatives in the tests; it is not used in production runs.
- **Short-bearing kernel.** Write it in Cartesian form, with the reduction

      I_100 = 2 * atan2(sqrt(1 - e^2), -e * cos(alpha)) / sqrt(1 - e^2)

  This removes the sign branch and the NaN at zero squeeze velocity. A
  prototype matched the legacy force to 2e-7 and ran about twice as fast:
  58 ns instead of 113 ns per force at `-O2`. The zero-eccentricity limit is
  coded explicitly.
- **Two consumers of the same headers:**
  - the AUTO executables;
  - a pybind11 module for Python, used for start solutions, tests, time
    integration and plotting orbits.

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

- **Reflection needs `-freflection`** in GCC 16. Set it on `autowhirl_core`, so
  that every consumer of the headers gets it.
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
  takes differences of a function that already contains `dfdu`, so with
  `JAC=0` it takes differences of differences and few correct digits remain.
  Analytical derivatives remove the inner difference; the outer one stays in
  AUTO.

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

- Derivatives agree with dual numbers to near rounding error, and with
  central differences as a second check. The short bearing is also compared
  with the legacy Jacobian.
- Force and derivatives agree with a high-precision reference over the whole
  range, including close to the singular states and to the wall.
- A CTest inspects the compiled kernel: no backward jumps, and no calls
  except the allowed elementary functions.
- Benchmarks record the time for the force alone and for force plus
  derivatives, compared with a plain loop version of the same equations.
  Compile time and code size are recorded too, because full unrolling can
  become slower once the code no longer fits the instruction cache.

### Asperity contact

Greenwood-Williamson contact keeps the journal inside the bearing and sets in
before the wall, depending on the surface roughness:

- **Contact pressure** in thesis scaling: p_e* = c_GW F_n(h(θ) c/σ_e), with
  h(θ) = 1 + ε cos θ, n = 3/2 for smooth-rough and n = 5/2 for rough-rough
  contact, and c_GW from eq. 4.12 (asperity density, radius and height
  spread, composite modulus).
- **Smooth everywhere.** F_n uses the erf approximation of eq. 2.16, which is
  valid for any film thickness. The force has continuous derivatives, so AUTO
  can continue straight through the onset of contact. There is no switch and
  no clamp.
- **Onset depends on the configuration.** Contact becomes noticeable at a
  minimum film thickness of a few σ_e, that is from ε ≈ 1 − k σ_e / c with k of
  about 3 to 4. With the thesis value c/σ_e = 50 that is about 0.92 to 0.94.
- **Force.** For an aligned journal the contact pressure is symmetric about
  the minimum film, so the force acts along the eccentricity direction only.
  It is a one-dimensional integral over θ (eq. 4.11) without a closed form,
  computed with a fixed quadrature rule that is unrolled at compile time. Its
  derivatives are calculated analytically at the same nodes. The number of
  points is a template parameter; it is chosen by measurement against a
  high-accuracy reference, because the integrand narrows as σ_e/c gets small.
- **Stop condition.** An eccentricity limit via a `pvls` measure and `UZSTOP`
  is only a safety stop (default 0.999); the contact force is what keeps the
  solution physical.

- **Friction along the bearing surface (optional, configurable).** Coulomb
  friction μ·p_e* acts tangentially wherever asperities touch, opposite to the
  sliding velocity of the journal surface: spin R·Ω plus the whirl velocity
  at that point. It can drive backward whirl when the journal rubs.
  - Integrated over θ together with the contact pressure, so it adds both a
    radial and a tangential force component.
  - The sign of the sliding velocity is smoothed (for example with tanh over a
    small regularisation velocity), so the model stays smooth for AUTO.
  - Configuration: on or off as a template parameter (off costs nothing),
    friction coefficient μ and regularisation velocity as AUTO parameters.
    That way μ can also be a continuation parameter.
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
  2. **Factorization and solution.** The matrices are symmetric positive
     definite, so no pivoting is needed and the operation sequence is known
     at compile time. A banded LDLᵀ (Cholesky without square roots) and both
     substitutions are generated as straight-line code. A nonpositive pivot
     (possible only for ε ≥ 1) is reported, not hidden.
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
    boundary has little effect on the force, because the pressure is zero
    there: the force error is of second order in the boundary error.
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
4. **Four states for balanced cases.** The oscillator is not needed there.
5. **Contact instead of hundreds of points against the wall.**
6. **Faster force evaluation:** matters little for analytical bearings, a lot
   for the Galerkin bearing.

Choose `NTST`, the tolerances, the contact quadrature and the Galerkin sizes
N and M by measurement: start from a tight reference and relax the settings
until a bifurcation speed shifts by more than 0.1 %.

## 6. Toolchain and project bootstrap

**Target platform: Debian-based Linux on x86-64.** Developed on Debian 13;
Ubuntu and other Debian derivatives are expected to work. arm64 is not
tested. macOS and Windows are not supported.

**mise** is the single entry point and the only tool installed by hand.
`mise.toml` pins every tool, including the compilers, and `mise.lock` records
the checksum of every download (for `linux-x64` only). On a new machine:

    # mise from its apt repository (Debian 11+, Ubuntu 22.04+), see
    # https://mise.jdx.dev/installing-mise.html#apt
    sudo apt install -y extrepo
    sudo extrepo enable mise
    sudo apt update
    sudo apt install -y mise

    # everything else, from the repository root
    mise trust && mise install     # compilers, CMake, Ninja, uv
    mise run setup                 # Python env, AUTO build, project build, git hooks

`mise run` sets up the tool paths itself, so shell activation
(`mise activate`) is optional.

| Area | Tool |
|---|---|
| Tool versions, checksums and tasks | mise (`mise.toml`, `mise.lock`) |
| C++ and Fortran compilers | GCC 16.2 from conda-forge via mise (below) |
| Python environment and dependencies | uv, `pyproject.toml` with dependency groups (`dev`, `docs`) |
| Python build backend | scikit-build-core, driving CMake for the pybind11 module |
| Python | CPython 3.15 (installed by uv); pydantic for validated input, dataclasses for plain records |
| Python lint, format, types | ruff (single quotes, 80 columns; PEP 8, Google docstrings, pyupgrade and more), ty |
| Tests | pytest; C++ unit tests registered with CTest |
| C++ build | CMake (`CMakeLists.txt`) and Ninja, C++26 |
| C++ format | clang-format (LLVM style), from the uv `dev` group |
| Git hooks | pre-commit (`.pre-commit-config.yaml`), from the uv `dev` group |
| Releases | git-cliff (`cliff.toml`) and gh, via mise |
| Docs | Zensical (`zensical.toml`), MathJax via arithmatex, mkdocstrings for the Python API |

Python itself is installed by uv; Zensical and the Python tools come from the
uv dependency groups. AUTO's source is downloaded by CMake at a pinned commit
with a checksum, so git is not needed for it either.

**Version policy.** Use the newest stable release of every tool that works
with the others, and the newest language standard it supports. Checked on
2026-12-26: except for the compiler, every tool is at its latest release
(Zensical has a patch update, 0.1.8). `mise outdated --bump` and
`uv tree --outdated` show what can be updated.

### Compilers: GCC 16 through mise

AUTO needs gfortran, and the executables link C++ and Fortran code, so the
C++ compiler and the Fortran runtime must come from the same GCC release.

conda-forge provides that, including Fortran. mise installs its packages
itself, with checksums in `mise.lock`; the conda program and conda
environments are not used, and Python and its packages still come from uv:

    [tools]
    "conda:gxx" = "16.2.0"
    "conda:gfortran" = "16.2.0"

    [env]
    CXX = "g++"
    FC = "gfortran"

GCC 16 is needed for expansion statements, reflection, packs in structured
bindings, `<mdspan>` and `<simd>`. xPack GCC, used for v0.1.0, stops at 15.2
and has none of these.

Consequences and limits:

- **Same version for both packages.** They share one C++ and Fortran runtime,
  so upgrade them together.
- **Separate install directories.** With CMake's own search paths, g++ would
  find the `libm` of the gfortran package and fail to link.
  `cmake/Auto07p.cmake` therefore links `libgfortran.a` and `libquadmath.a` by
  their full path.
- **Existing build directories keep their old compiler.** Remove
  `build/release` and `build/python` after a compiler upgrade.
- **No C compiler.** mise puts only `g++` and `gfortran` on `PATH`; the build
  has no C sources.
- **Disk space.** Each of the two packages carries a complete GCC: 2.1 GB
  together. This also makes the CI cache larger.
- **Runtime libraries.** The AUTO executables and the pybind11 module link the
  C++ and Fortran runtime statically. Verified with `ldd` for GCC 16: they need
  only the system's `libc` and `libm` (glibc 2.34 or newer), so they run
  without mise on the path and do not clash with the libraries loaded by
  Python.
- **What the host still provides.** A few Debian packages that belong to the
  operating system, not to the project:
  - `mise` itself, from its apt repository (above);
  - the X11/OpenGL libraries the Qt wheels behind mlpyqtgraph load at run
    time (for example `libgl1`, `libegl1`, `libxkbcommon-x11-0`,
    `libxcb-cursor0`). Studies and examples always plot, so CI needs the
    ones that Qt loads without a display too.
  `mise run doctor` checks the Qt libraries with `dpkg` and prints the
  `apt install` line for whatever is missing. It does not run `sudo` itself.
  `libc6-dev` is not needed: this GCC brings its own C library headers and
  start-up files. Verified by building with those of the system hidden.
- **Fallback.** If conda-forge or mise's conda backend stops working for this,
  a GCC 16 release of xPack would be an alternative source of the same
  compiler.

### Tasks

| Task | Does |
|---|---|
| `mise run doctor` | Check the platform, that the pinned tools come from mise, and the host packages (`dpkg`) |
| `mise run setup` | `doctor`, `build`, then `hooks` |
| `mise run hooks` | Install the pre-commit and commit-msg git hooks |
| `mise run sync` | `uv sync`: Python, tools and the package with its module; lint and docs depend on it |
| `mise run build` | CMake build (AUTO, model executables, C++ tests), then `sync` |
| `mise run test` | pytest and CTest |
| `mise run lint` | ruff check, ruff format --check, ty check, clang-format check, actionlint |
| `mise run lint:commits` | Check the commit messages that are not on `origin/main` yet |
| `mise run format` | ruff format, clang-format |
| `mise run docs` | Build the Zensical site; `docs:serve` for live preview |
| `mise run examples` | Run the scripts in `examples/` and save their plots; no windows, so it also runs in CI |
| `mise run release` | Show the next version and its release notes |
| `mise run release:publish` | Create the GitHub release if one is due; CI on `main` only |
| `mise run check` | lint, lint:commits, test, examples and docs in sequence, as CI runs them |

### Git hooks

`mise run setup` installs the hooks, so every checkout has them:

- **commit-msg:** the message must be a conventional commit
  (conventional-pre-commit). The release tooling depends on this.
- **pre-commit:** quick checks on the changed files only: ruff, ty,
  clang-format, actionlint, TOML and YAML syntax, whitespace, conflict markers
  and large files. Linters are the versions locked by uv and mise, the same as
  in `mise run lint`.

Tests are too slow for a hook; they run in CI on pull requests.

### Continuous integration

CI (GitHub Actions, `.github/workflows/ci.yml`) runs only these tasks: a
shared setup action installs mise and the locked tools, then the jobs run
`lint`; `lint:commits` (pull requests); `setup`, `test` and `examples`; and
`docs`. Pushes to `main` publish the site to GitHub Pages and run the release
job.

### Releases

Every push to `main` that passes CI is released automatically if its commits
call for it. git-cliff derives the version and the notes ("styled and scoped"
format) from the commits since the last tag; gh creates the tag and the GitHub
release. Breaking changes of any type give a major release, also from 0.x;
`feat` a minor; `fix`, `perf` and `revert` a patch; other types none. The first
release is 0.1.0. The version is the git tag and is recorded nowhere else: nothing is
committed back to `main`, and the code has no version. `pyproject.toml` must
have one, so it holds an unused `0.0.0`.

## 7. Documentation

Zensical builds the site from `docs/`, configured in `zensical.toml` at the
root. Equations are written in LaTeX and rendered with MathJax; each one has
a label that code comments and tests cite.

`docs/` holds only the published documentation. Planning material lives
outside it (section 8), so it never ends up on the site.

    docs/
      index.md               overview, quick start (mise install, mise run setup)
      theory/
        scaling.md           dimensionless quantities, the single convention
        reynolds.md          Reynolds equation, film thickness, cavitation (Gümbel)
        short-bearing.md     Ocvirk solution, impedance form, singular limits
        long-bearing.md      Sommerfeld solution with Gross boundary condition
        hybrid-bearing.md    van de Vrande combination
        contact.md           Greenwood-Williamson, erf approximation, contact force,
                             optional Coulomb friction
        rotor-symmetric.md   equations of motion, unbalance forcing, AUTO form
        rotor-misaligned.md  phase 5
        galerkin-bearing.md  phase 6: ansatz, weighted residual, eq. 4.31 system
      numerics/
        auto/                AUTO-07p integration:
          index.md           flow of a run, terms, build
          files.md           fort.* files and their columns
          point-types.md     type codes
          constants.md       all constants with defaults
          checking.md        judging a result
          demo.md            the "ab" toolchain check
        accuracy.md          settings study results
      api/                   generated from docstrings by mkdocstrings
      development/           contributor guide: conventions, adding a model

**Rule for every model:** its theory page states the equations, their analytical
derivatives, scaling, assumptions, limits (for example ε → 0, zero squeeze
velocity, L/D → 0 or ∞), numerically stable forms and the checks that will
validate it. The page is reviewed before the C++
code is written. Where a source has an error, the page says so (for example,
eq. 4.23 in the thesis has the wrong overall sign). Known errors in the thesis
are listed in `.claude/skills/documentation/thesis-errata.md`.

## 8. Repository layout

    mise.toml               pinned tools and tasks
    pyproject.toml          uv project, scikit-build-core, ruff, ty, pytest
    CMakeLists.txt          AUTO build, AUTO executables, pybind11 module
    zensical.toml           documentation site
    .pre-commit-config.yaml git hooks
    cliff.toml              release versions and notes
    cpp/include/autowhirl/  model core: bearings/, contact/, rotors/,
                            linalg/ (compile-time solvers), dual.hpp
    cpp/auto/               AUTO entry points, one file per model
    cpp/python/             pybind11 bindings
    cpp/tests/              C++ unit tests (CTest)
    src/autowhirl/          Python package (below)
    tests/                  pytest, with tests/reference/ (compact 2014 data)
    cmake/                  AUTO-07p build (Auto07p.cmake)
    studies/                TOML study files
    examples/               example scripts, run by `mise run examples`
    .github/                CI workflow and its mise setup action
    tools/                  doctor.sh, release and commit checks,
                            reference-data extraction
    docs/                   Zensical sources, published documentation only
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
| `auto/runner.py` | Work directory, executable, timeout, logs, parallel runs |
| `models.py` | Model registry: executable name, state and parameter names, default plot quantities and axis labels, pybind11 handle |
| `start.py` | Static equilibrium and exact periodic start |
| `study.py` | Continuation recipes (Hopf, periodic orbits, period-doubling cascade, two-parameter curves) from a TOML study file; each recipe names its default plots |
| `branch.py` | `Branch` and `Point` objects: data, stability, bifurcation labels, multipliers |
| `plotting.py` | The preconfigured plots (below) with mlpyqtgraph: on screen or saved to file |
| `cli.py` | `autowhirl run studies/x.toml` runs and plots; `autowhirl plot <result>` plots a stored result again |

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

- **One style.** Stable parts are solid and unstable parts dashed; each type
  of special point has its own marker and a legend entry. Axes carry the name
  and symbol used on the theory pages.
- **Shown and saved.** `autowhirl run` saves the plots in `plots/` in the
  result directory and then opens them. `--no-show` only saves them; this is
  also what happens without a display, as in CI.
- **Adjustable.** An optional `[plots]` table in the study file changes the
  quantities, the axis limits or the selection of plots.
- **Separate from the computation.** Plots are made from the stored result
  only, so a failed or incomplete run still shows the branches it reached, and
  replotting never runs AUTO.
- **Tested.** Every recipe has a test that its default plots are created from
  a stored result. A recipe without default plots is not finished.

MATLAB behaviour to match:

| Legacy | New |
|---|---|
| `calc_initial_sol`, `write_initial_sol`, `initial/ode_impedance.c` | `start.py` |
| `*.auto`, `runall.sh` | `study.py` and the CLI |
| `auto_interpreter` | `auto/files.py` and `branch.py`. Stability comes from the sign of the point number in branch files; the 2014 data confirm this matches the multiplier count |
| `auto_plotter`, `auto_bif_plotter`, `post_process_*` | `plotting.py` |
| Multiplier movie | Linked views: pick a point, see its orbit and multipliers |
| `output_overview.tex` | Generated overview figure grid |

mlpyqtgraph can only export from its 3D axis. 2D export has to be added there
or done with pyqtgraph's exporters. Saving plots depends on it, with and
without a display, so this is settled first in phase 1.

## 9. Phases and validation

| Phase | Work | Done when |
|---|---|---|
| **0. Skeleton and toolchain** (done) | `mise.toml`, uv project, CMake with AUTO at a pinned commit, Zensical site with math, first commit, git hooks, release tooling | On a clean checkout, `mise install && mise run setup && mise run check` passes; a trivial C++ model (an AUTO demo rewritten) runs from Python and its branch is read back; a non-conventional commit message is rejected; a push to `main` creates a release |
| **1. Theory and reference data** | Theory pages: scaling, Reynolds, short bearing, symmetric rotor, AUTO form. Extraction script into `tests/reference/`, file readers, `Branch`, `plotting.py` with 2D export and the bifurcation diagram | Pages reviewed; 2014 diagrams redrawn from the extracted data; `mise run examples` saves the diagram of the AUTO demo, also in CI |
| **2. Short bearing and symmetric rotor** | C++ core with the compile-time kernel approach, analytical derivatives passed to AUTO (`JAC=1`), dual numbers for the tests, pybind11 module | Force and Jacobian match legacy; singular states correct; `dfdp` correct for speed, unbalance and load; all kernel checks (section 5) pass |
| **3. Reproduce 2014** | Start solutions, runner, study recipes with their default plots, CLI, settings study | Hopf and period-doubling speeds of 3 trial cases match within 0.1 %, then all 61 (contact off); one command runs a case and shows its bifurcation diagram, orbits and multipliers; the sweep gives the overview grid |
| **4. Long, hybrid, contact** | Theory pages first, including the derivatives, then the models as compile-time kernels, contact with optional friction; two-parameter curves and the stability map plot | Each model passes its limit checks and all kernel checks; the a = 0 and a = 0.1 cases continue past the 2014 failures with contact on; first stability map in (speed, unbalance) plotted by its study |
| **5. Misaligned rotor** | Theory page, 10-state model with all bearing types and analytical derivatives | Matches the 2014 misaligned results; derivatives match dual numbers; default plots show both bearings |
| **6. Galerkin bearing** | Theory page from thesis sec. 4.3, one compile-time kernel from assembly and linear solution to force and Jacobian, aligned then misaligned | Converges to short and long limits; all kernel checks pass; reproduces thesis figures with preconfigured plots; time per evaluation of force and Jacobian measured |
| **7. Interactive views** | Link the preconfigured plots: pick a point in the diagram, see its orbit and multipliers | Usable for exploring a result |

### Known problems

Found while documenting AUTO (2026-12-26), confirmed with test runs or in
AUTO's source. A phase is done only when its problems are solved and the
references to `archive/` that it no longer needs are gone (section 3).
Remove a row when it is solved, together with any warning about it in
`docs/numerics/auto/`.

| Problem | Consequence | Solution | Phase |
|---|---|---|---|
| `read_branches` splits the header of `fort.7` on spaces, but periodic orbits have columns such as `MAX U(1)` | Reading any run with `IPS = 2` raises `ValueError`. The 2014 branch files have such columns too | Read the header by column width; test with a real periodic-orbit file | 1 |
| Branch numbers of periodic orbits are negative, and point numbers start again at 1 after 9999 | `Branch.number` and `Branch.points` are not what a user expects | Decide in `Branch` how to present both | 1 |
| A positive point number means "unstable or unknown"; on two-parameter curves (`ISW = 2`) it is always positive | `Branch.stable` reports unknown stability as unstable, so plots would too | Represent unknown stability separately | 1, before the diagrams |
| 2D plots cannot be exported (section 8) | Plots cannot be saved | Settle first in phase 1 | 1 |
| The C++ interface ignores `ijac` and supplies no derivatives, so runs need `JAC = 0` | AUTO uses finite differences, on two-parameter curves even differences of differences | Fill `dfdu` and `dfdp` in the interface as `ijac` asks; make `JAC = 1` the default for models with derivatives | 2 |
| `run` returns normally when AUTO stops with `MX` | A branch that ended too early looks complete | Report it in `RunResult` with a warning; keep the branch, do not raise | 3 |
| `NMX` has no limit by default, and `fort.9` is not limited either | A run can continue until the timeout; one wrote 669 MB in 20 s | Make `NMX` required | 3 |
| With `ITNW` below 3 AUTO enlarges a failed step and can retry forever | The run hangs until the timeout | Require `ITNW >= 3` in `Constants` | 3 |
| Without a `workdir`, `run` leaves its directory in `/tmp` | Failed or repeated runs fill the disk | Studies use their result directory; decide when to clean up temporary ones | 3 |
| `fort.7` leaves out states when these and the parameters in `ICP` exceed seven columns | The unbalanced symmetric rotor (6 states) already loses some, as in the 2014 files; the misaligned rotor (10 states) more | Compute plot quantities such as the maximum eccentricity in `pvls`, or read them from `fort.8` | 3 |

Trial cases for phase 3:

- F0 = 1, a = 0: Hopf point at speed 2.735;
- F0 = 2, a = 0.2: period doublings at 2.396 and 3.960;
- F0 = 6, a = 0.4: period-doubling cascade.

Validation throughout:

- **Forces:** the legacy short-bearing header as oracle, finite differences,
  the classical static attitude angle, numerical pressure integration, and
  the limits stated on each theory page.
- **Bifurcations:** compact 2014 reference data (special points and sampled
  branches as CSV, well under 1 MB), extracted from `archive/` by a script.
  Points above eccentricity 0.99 are excluded from the comparison.
- **Stability:** time integration with SciPy on the pybind11 model, on both
  sides of selected bifurcations, independent of AUTO.

## 10. Decisions taken

1. **Hybrid bearing:** the van de Vrande (2001) formulation, eq. 4.17 on
   p. 37. The theory page cites it directly; the legacy MEX code is only a
   numerical cross-check.
2. **Friction:** optional Coulomb friction along the bearing surface,
   configurable (section 5).
3. **Contact:** Greenwood-Williamson asperity contact only; no bulk-contact
   term.
4. **Flow factors:** not used.
5. **Porous bearings:** out of scope.
6. **Galerkin bearing:** derived from the theory in the thesis, implemented
   with template metaprogramming. That covers the whole calculation: assembly,
   linear solution, force and Jacobian (section 5).
7. **Toolchain:** only mise is installed by hand. mise installs GCC
   (C++, Fortran; conda-forge packages), CMake, Ninja and uv; uv installs
   Python and the Python tools, including clang-format. No conda program or
   environments, no system compiler packages.
8. **Platform:** Debian-based Linux on x86-64 only. No macOS, no Windows.
9. **Python:** 3.15. Python standards live in the project skill
   `.claude/skills/python-standards/`, enforced where possible by ruff and
   ty. Data that needs validation (constants, study files, user input) uses
   pydantic; plain records and array containers use frozen dataclasses.
10. **Git hooks:** pre-commit, installed by `mise run setup`. Quick checks
    and the commit message only, no tests.
11. **Releases:** git-cliff and gh instead of semantic-release as in
    cubinterpp: same result without Node.js, and pinned by mise.
12. **Plots:** every study recipe and example has preconfigured plots, shown
    and saved by the command that runs it (section 8).
13. **Compile-time kernels:** every bearing model is unrolled and optimized at
    compile time, from journal state to force and derivatives.
14. **Derivatives:** analytical for all models, states and continuation
    parameters. Dual numbers and finite differences only check them.

15. **Language versions:** the newest that the tools support together: C++26
    with GCC 16 and Python 3.15 (sections 5 and 6).

No questions are open. New ones go here.

## Sources

- Thesis: S.W. van Buuren, *Modeling and simulation of porous journal
  bearings in multibody systems*, KIT Scientific Publishing, 2013,
  https://publikationen.bibliothek.kit.edu/en/1000036099
- B.L. van de Vrande, *Nonlinear Dynamics of Elementary Rotor Systems with
  Compliant Plain Journal Bearings*, PhD thesis, TU Eindhoven, 2001.
- AUTO-07p: https://github.com/auto-07p/auto-07p (see
  `python/auto/runAUTO.py` for the file interface used above)
- mise backends: https://mise.jdx.dev/dev-tools/backends/ and the GitHub
  backend: https://mise.jdx.dev/dev-tools/backends/github.html
- C++ features by GCC version: https://gcc.gnu.org/projects/cxx-status.html
- mise's conda backend: https://mise.jdx.dev/dev-tools/backends/conda.html
- xPack GCC: https://github.com/xpack-dev-tools/gcc-xpack
- Zensical math and mkdocstrings:
  https://zensical.org/docs/compatibility/markdown/python-markdown-extensions/
  and https://zensical.org/docs/compatibility/mkdocs/plugins/
