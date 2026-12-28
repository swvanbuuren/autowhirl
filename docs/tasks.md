# Tasks

Everything in autowhirl runs through mise tasks: the analyses as well as
building, testing and writing documentation. This page lists all of them. In a
terminal, `mise tasks` shows the same list. Run the tasks from the repository
root, after the [installation](development/setup.md#installing).

```sh
mise run example          # run a task
mise run sym:short --help # show its options
```

Each task first builds what it needs, so none of them has to be prepared.

## Analyses

There is one task per combination of rotor and bearing, named
`<rotor>:<bearing>`. `mise run 'sym:*'` runs all tasks of the symmetric rotor.

| Task | Rotor | Bearings | Calculates | Results |
|---|---|---|---|---|
| `mise run sym:short` | Symmetric | Short | Hopf points of the balanced rotor; with `--unbalance` or `--sweep` also periodic orbits, period doublings and stability | [Symmetric rotor on short bearings](results/symmetric/short.md) |
| `mise run accuracy` | Symmetric | Short | Influence of AUTO's settings on the bifurcation speeds, in about 2 minutes | [Accuracy](numerics/accuracy.md) |
| `mise run example` | None: AUTO's demo `ab` | None | Equilibria and periodic orbits of a chemical reactor, as a first example | [Demo model](numerics/auto/demo.md#results) |

### Options

| Option | Tasks | Effect | Default |
|---|---|---|---|
| `--show` | `sym:short`, `example` | Open the plots in a window, to [zoom and inspect](numerics/auto/demo.md#running-the-demo) | Only save them |
| `--load <F0*>` | `sym:short` | Run only this [load](theory/scaling.md#reference-frequency-and-load) | 0.5, 1, 2, 3, 4, 5, 6, 7 and 8 |
| `--unbalance <a*>` | `sym:short` | Follow the periodic orbits for this [unbalance](theory/scaling.md#quantities); 0 gives the self-excited whirl | Only the Hopf points |
| `--sweep` | `sym:short` | Follow the periodic orbits for all loads and the unbalances 0, 0.1, ..., 0.6, in 2 to 3 minutes. Combine it with `--load` for one load | Only the Hopf points |
| `--kappa <R/L>` | `sym:short` | Set the [slenderness](theory/scaling.md#quantities) of the bearings | 0.5, which is \(L/D = 1\) |

For example:

```sh
mise run sym:short                         # all nine loads
mise run sym:short --load 3 --show         # one load, with the plot on screen
mise run sym:short --load 3 --kappa 1      # the same for L/D = 1/2
mise run sym:short --load 6 --unbalance 0.4 --show   # orbits of one case
mise run sym:short --unbalance 0.2         # orbits for all nine loads
mise run sym:short --sweep                 # all 63 cases
```

The loads, unbalances and speed range are in the study file
`studies/sym-short.toml`. To use other values, copy the file, change it and run
it with `mise exec -- uv run autowhirl run <file>`, which has the same options.
The `Study` and `Plots` classes describe [all its entries](api/study.md).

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
previous one:

| Task | Plots | Files of AUTO |
|---|---|---|
| `sym:short` | `build/sym-short/plots/equilibria.png` | `build/sym-short/hopf/<case>/` |
| `sym:short --unbalance`, `--sweep` | `build/sym-short/<case>/plots/`, and for several cases `build/sym-short/plots/overview.png` | `build/sym-short/<case>/` |
| `accuracy` | None | `build/accuracy/` |
| `example` | `build/example/plots/` | `build/example/ab/`, `build/example/ab-orbits/` |

A case is named after its parameters, such as `load=6_unbalance=0.4_kappa=0.5`. Its
plots are the bifurcation diagram, the orbits at the special points and the
Floquet multipliers. `result.json` in its directory records the study, the
versions of the programs and the finished runs. If AUTO fails in one case, the
others continue, and the plots show the branches that were finished.

Stored results can be plotted again without a new calculation, for one case or
for all of them:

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
| `mise run test:sweep` | Compare all 61 cases with the results of 2014, in about 2 minutes; not part of `check` |
| `mise run test:sanitize` | The C++ tests with AddressSanitizer, UBSan and GCC's static analyzer |
| `mise run bench` | Time the bearing kernels, and report their code size and compile time. Use an idle computer; not part of `check` |
| `mise run lint` | ruff, ty, clang-format, shellcheck and arbitre checks |
| `mise run lint:commits` | Check the commit messages that are not on `origin/main` yet |
| `mise run format` | Format Python and C++ sources |
| `mise run check` | `lint`, `lint:commits`, `test`, `test:sanitize`, `example`, `sym:short` and `docs` in sequence: what CI runs |

### Documentation and releases

| Task | Does |
|---|---|
| `mise run docs` | Build this site into `site/` |
| `mise run docs:serve` | Serve this site with live reload |
| `mise run docs:figures` | Run the example and the sweep, and copy their diagrams into `docs/`; run it when results change and commit the images |
| `mise run release` | Show the next version and its release notes |
| `mise run release:publish` | Create the GitHub release if one is due; CI on `main` only |
