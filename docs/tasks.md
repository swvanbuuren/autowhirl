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

| Task | Rotor | Bearings | Calculates | Theory and results |
|---|---|---|---|---|
| `mise run sym:short` | Symmetric | Short | Equilibria and Hopf points of the balanced rotor | [Symmetric rotor](theory/rotor-symmetric.md#results) |
| `mise run example` | None: AUTO's demo `ab` | None | Equilibria and periodic orbits of a chemical reactor, as a first example | [Demo model](numerics/auto/demo.md#results) |

### Options

| Option | Tasks | Effect | Default |
|---|---|---|---|
| `--show` | `sym:short`, `example` | Open the plots in a window, to [zoom and inspect](numerics/auto/demo.md#running-the-demo) | Only save them |
| `--load <F0*>` | `sym:short` | Run only this [load](theory/scaling.md#reference-frequency-and-load) | 0.5, 1, 2, 3, 4, 5, 6, 7 and 8 |
| `--kappa <R/L>` | `sym:short` | Set the [slenderness](theory/scaling.md#quantities) of the bearings | 0.5, which is \(L/D = 1\) |

For example:

```sh
mise run sym:short                         # all nine loads
mise run sym:short --load 3 --show         # one load, with the plot on screen
mise run sym:short --load 3 --kappa 1      # the same for L/D = 1/2
```

### Output

Every run prints its special points and replaces the results of the previous one:

| Task | Plots | Files of AUTO |
|---|---|---|
| `sym:short` | `build/sym-short/plots/` | `build/sym-short/load=<F0*>_kappa=<R/L>/` |
| `example` | `build/example/plots/` | `build/example/ab/`, `build/example/ab-orbits/` |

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
| `mise run docs:figures` | Run all analyses and copy their diagrams into `docs/`; run it when results change and commit the images |
| `mise run release` | Show the next version and its release notes |
| `mise run release:publish` | Create the GitHub release if one is due; CI on `main` only |
