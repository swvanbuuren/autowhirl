# Tasks

Everything in autowhirl runs through mise tasks: the analyses as well as
building, testing and writing documentation. This page lists all of them. In a
terminal, `mise tasks` shows the same list. Run the tasks from the repository
root, after the [installation](development/setup.md#installing).

```sh
mise run example          # run a task
mise run sym:short --help # show its options
```

Each task first builds what it needs, so none of them has to be prepared. All tasks that
compile or calculate share at most 60% of the memory, so they cannot block the computer. A task
that needs more is stopped with the message `Killed`.

## Analyses

There is one task per combination of rotor and bearing, named
`<rotor>:<bearing>`. `mise run 'sym:*'` runs all tasks of the symmetric rotor, and
`mise run 'mis:*'` those of the misaligned rotor.

| Task | Rotor | Bearings | Calculates | Results |
|---|---|---|---|---|
| `mise run sym:short` | Symmetric | Short | Hopf points of the balanced rotor; with options also periodic orbits, period doublings, stability and stability maps | [Symmetric rotor on short bearings](results/symmetric/short.md) |
| `mise run sym:long` | Symmetric | Long | The same | [Symmetric rotor on long bearings](results/symmetric/long.md) |
| `mise run sym:hybrid` | Symmetric | Hybrid | The same | [Symmetric rotor on hybrid bearings](results/symmetric/hybrid.md) |
| `mise run sym:galerkin` | Symmetric | Galerkin | The same | [Symmetric rotor on Galerkin bearings](results/symmetric/galerkin.md) |
| `mise run mis:short` | Misaligned | Short | Hopf points of the cylindrical and the conical motion; with options also periodic orbits for unbalances with a phase between them, period doublings, stability and stability maps | [Misaligned rotor on short bearings](results/misaligned/short.md) |
| `mise run mis:long` | Misaligned | Long | The same | [Misaligned rotor on long bearings](results/misaligned/long.md) |
| `mise run mis:hybrid` | Misaligned | Hybrid | The same | [Misaligned rotor on hybrid bearings](results/misaligned/hybrid.md) |
| `mise run mis:galerkin` | Misaligned | Galerkin | The same | [Misaligned rotor on Galerkin bearings](results/misaligned/galerkin.md) |
| `mise run bearings` | None | All | Load capacity, stiffness and damping of a resting journal | [Bearings](results/bearings.md) |
| `mise run accuracy` | Symmetric | Short | Influence of AUTO's settings on the bifurcation speeds, in about 2 minutes | [Accuracy](numerics/accuracy.md) |
| `mise run accuracy:galerkin` | Symmetric | Galerkin | Influence of the number of harmonics and axial functions, in about 3 minutes and 1 minute for the first build | [Accuracy](numerics/accuracy.md#size-of-the-galerkin-bearing) |
| `mise run accuracy:tilted` | Misaligned | Galerkin | Influence of the number of harmonics, axial functions and cross-sections for a tilted journal, in about 45 minutes | [Accuracy](numerics/accuracy.md#size-of-the-galerkin-bearing-with-a-tilted-journal) |
| `mise run accuracy:integration` | Symmetric | Short | Influence of the number of revolutions and the tolerance on the motions found by integration in time, in about 1 minute | [Integration in time](numerics/integration.md#settings) |
| `mise run example` | None: AUTO's demo `ab` | None | Equilibria and periodic orbits of a chemical reactor, as a first example | [Demo model](numerics/auto/demo.md#results) |

### Options

| Option | Tasks | Effect | Default |
|---|---|---|---|
| `--show` | `sym:*`, `mis:*`, `bearings`, `example` | Open the plots in a window, to [zoom and inspect](numerics/auto/demo.md#running-the-demo) | Only save them |
| `--load <F0*>` | `sym:*`, `mis:*` | Run only this [load](theory/scaling.md#reference-frequency-and-load) | 0.5, 1, 2, 3, 4, 5, 6, 7 and 8; for `mis:*` 0.5, 1 and 2 |
| `--unbalance <a*>` | `sym:*`, `mis:*` | Follow the periodic orbits for this [unbalance](theory/scaling.md#quantities); 0 gives the self-excited whirl. For `mis:*` this runs all phases, unless `--phase` selects one | Only the Hopf points |
| `--phase <degrees>` | `mis:*` | Use only this [angle](theory/rotors/misaligned.md#assumptions) between the unbalances at the two bearings | 0, 22.5, 45, 90 and 180; with `--map` 0 |
| `--sweep` | `sym:*`, `mis:*` | Follow the periodic orbits for all loads and the unbalances 0, 0.1, ..., 0.6, in 2 to 6 minutes. For `mis:*`: the unbalances 0 to 0.3 and all phases, in 11 to 19 minutes. Combine it with `--load` for one load | Only the Hopf points |
| `--map <F0*>` | `sym:*`, `mis:*` | For this load, follow the period doublings, folds and torus bifurcations with speed and unbalance as free parameters, in 1 to 2 minutes, and for `mis:*` in 5 to 14 minutes. Gives a [stability map](results/index.md#reading-the-diagrams) | Only the Hopf points |
| `--integrate` | `sym:*`, `mis:*` | With `--unbalance` or `--sweep`: where no motion of AUTO is stable, find the periodic, quasi-periodic or chaotic motion by [integration in time](numerics/integration.md). Adds seconds to a case, or up to a few minutes with contact, and 1 to 13 minutes to a sweep | Leave these ranges empty |
| `--tilted-film` | `mis:galerkin` | Calculate the film between a [journal that tilts within its bearing](theory/bearings/galerkin-tilted.md) and the bearing, instead of a parallel journal. The eccentricity ratios are then the largest ones at the ends of the bearings | Parallel journals |
| `--contact` | `sym:*`, `mis:*` | Add [asperity contact](theory/bearings/contact.md) with \(c_\mathrm{GW} = 30\) and \(\Lambda = 50\). A calculation then stops at \(\varepsilon = 0.999\) instead of 0.99, and with Galerkin bearings at 0.995 | No contact |
| `--friction <mu_c>` | `sym:*`, `mis:*` | Add asperity contact with this [friction coefficient](theory/bearings/contact.md#friction) | 0 |
| `--kappa <R/L>` | `sym:*`, `mis:*`, `bearings` | Set the [slenderness](theory/scaling.md#quantities) of the bearings; without influence on long bearings | 0.5, which is \(L/D = 1\) |

For example:

```sh
mise run sym:short                         # all nine loads
mise run sym:short --load 3 --show         # one load, with the plot on screen
mise run sym:short --load 3 --kappa 1      # the same for L/D = 1/2
mise run sym:short --load 6 --unbalance 0.4 --show   # orbits of one case
mise run sym:short --load 6 --unbalance 0.4 --integrate   # with chaotic motion
mise run sym:short --unbalance 0.2         # orbits for all nine loads
mise run sym:short --sweep                 # all 63 cases
mise run sym:hybrid --sweep --contact      # the same with another model
mise run sym:short --map 2 --contact       # stability map for one load
mise run mis:short --load 0.5 --unbalance 0.1 --phase 22.5   # two unbalances
```

`--unbalance`, `--sweep` and `--map` exclude each other.

The loads, unbalances and speed range are in the study file of each model, such
as `studies/sym-short.toml`. To use other values, copy the file, change it and run
it with `mise exec -- uv run autowhirl run <file>`, which has the same options.
The `Study`, `Contact` and `Plots` classes describe [all its entries](api/study.md).

### Output

A run of one case shows its progress while AUTO calculates:

```text
period-2
  point   62  speed  3.93884  eccentricity 0.65496  PD
  point   95  speed  4.50945  eccentricity 0.67398  unstable
```

Each block is a branch, here the one of period 2. It lists every
[special point](numerics/auto/point-types.md) as soon as AUTO finds it, here a
period doubling (`PD`), and twice per second the last point with its stability. If
AUTO [missed a point](numerics/accuracy.md#points-that-auto-misses), the branch
starts again with smaller steps. A run of several cases calculates them in parallel
and lists each case when it is finished.

At the end a run prints its special points. It replaces the results of the
previous one. The table shows the directories for the symmetric rotor on short
bearings; those of the other models begin with `build/sym-long/`, `build/mis-short/`
and so on, and with contact with `build/sym-short-contact/`:

| Task | Plots | Files of AUTO |
|---|---|---|
| `sym:short` | `build/sym-short/plots/equilibria.png` | `build/sym-short/hopf/<case>/` |
| `sym:short --unbalance`, `--sweep` | `build/sym-short/<case>/plots/`, and for several cases `build/sym-short/plots/overview.png` | `build/sym-short/<case>/` |
| `sym:short --map` | `build/sym-short/map_load=<F0*>_kappa=<R/L>/plots/` | `curves/` and one directory per unbalance next to the plots |
| `bearings` | `build/bearings/kappa=<R/L>/plots/` | None |
| `accuracy`, `accuracy:galerkin`, `accuracy:tilted`, `accuracy:integration` | None | `build/accuracy/`, `build/accuracy-galerkin/`, `build/accuracy-tilted/`, `build/accuracy-integration/` |
| `example` | `build/example/plots/` | `build/example/ab/`, `build/example/ab-orbits/` |

A case is named after its parameters, such as `load=6_unbalance=0.4_kappa=0.5`, and for
the misaligned rotor `load=0.5_unbalance=0.1_phase=22.5_kappa=0.5`. A sweep of that
rotor gives one overview per load, such as `overview_load=0.5.png`. The plots of a case
are the bifurcation diagram, the orbits at the special points and the Floquet
multipliers. With `--integrate` there are also sections of the integrated motions, which are
stored in `motions.npz`, and the output lists them by ranges of speed:

```text
  integrated: motion, speeds, largest eccentricity
  rising   chaotic           4.402 -  5.545   0.79094
```

`result.json` in its directory records the study, the
versions of the programs and the finished runs; for a map this is `map.json`. If AUTO fails in one case, the
others continue, and the plots show the branches that were finished.

Stored results can be plotted again without a new calculation, for one case, one
map or all cases together:

```sh
mise exec -- uv run autowhirl plot build/sym-short/load=6_unbalance=0.4_kappa=0.5 --show
mise exec -- uv run autowhirl plot build/sym-short --show
```

[Files](numerics/auto/files.md) explains the files of AUTO, and
[Checking a run](numerics/auto/checking.md) how to judge a result.

## Development

[Setup](development/setup.md) describes the installation, the git
hooks, releases and continuous integration.

### Setting up and building

| Task | Does |
|---|---|
| `mise run doctor` | Check the platform, the pinned tools and the host packages |
| `mise run setup` | `doctor`, `build`, then `hooks` |
| `mise run hooks` | Install the git hooks |
| `mise run sync` | Install Python, the Python tools and the package with its module (uv) |
| `mise run configure` | Configure the C++ build (CMake); the build tasks do this themselves |
| `mise run build` | Build AUTO, the model executables and C++ tests (CMake, `build/release`), then the Python environment and module (uv) |
| `mise run build:auto` | Build only AUTO and the model executables, without the C++ tests |

### Testing and checking

| Task | Does |
|---|---|
| `mise run test` | All C++ tests (CTest) and Python tests (pytest) |
| `mise run test:sweep` | Compare all cases that were calculated in 2014 with those results: 61 of the symmetric and 12 of the misaligned rotor, in about 5 minutes; not part of `check` |
| `mise run test:sanitize` | The C++ tests with AddressSanitizer and UBSan, and GCC's static analyzer on all models |
| `mise run bench` | Time the bearing and contact kernels, and report their code size and compile time. Use an idle computer; not part of `check` |
| `mise run lint` | ruff, ty, clang-format, shellcheck and arbitre checks, and the safety rules for C++ |
| `mise run lint:commits` | Check the commit messages that are not on `origin/main` yet |
| `mise run format` | Format Python and C++ sources |
| `mise run check` | `lint`, `lint:commits`, `test`, `test:sanitize`, `example`, `sym:short`, `sym:long`, `sym:hybrid --contact`, `sym:galerkin --contact`, `mis:short`, `mis:long`, `mis:hybrid --contact`, `mis:galerkin --contact`, `bearings` and `docs` in sequence: what CI runs |

### Documentation and releases

| Task | Does |
|---|---|
| `mise run docs` | Build this site into `site/` |
| `mise run docs:serve` | Serve this site with live reload |
| `mise run docs:hybrid` | Draw the comparison of two definitions of the hybrid bearing for its [theory page](theory/bearings/hybrid.md#improvement-on-van-de-vrande) |
| `mise run docs:schematics` | Draw the figures of the theory pages from their equations |
| `mise run docs:figures` | Run the example, the sweeps and the stability maps, and copy their diagrams into `docs/`; run it when results change and commit the images |
| `mise run docs:figures-tilted` | The same for the sweep with the film of tilted journals, in about 10 hours |
| `mise run release` | Show the next version and its release notes |
| `mise run release:publish` | Create the GitHub release if one is due; CI on `main` only |
