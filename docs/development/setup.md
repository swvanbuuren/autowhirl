# Setup and tasks

Supported platform: Debian-based Linux (Debian 12+, Ubuntu 22.04+) on
x86-64.

## Installing

Only mise is installed by hand, from its
[apt repository](https://mise.jdx.dev/installing-mise.html#apt):

```sh
sudo apt install -y extrepo
sudo extrepo enable mise
sudo apt update
sudo apt install -y mise
```

The plots use Qt, which needs a few system libraries. A desktop usually has
them:

```sh
sudo apt install -y libegl1 libgl1 libxkbcommon0 libfontconfig1 \
  libdbus-1-3 libglib2.0-0
sudo apt install -y libxkbcommon-x11-0 libxcb-cursor0   # plots on screen
```

From the repository root:

```sh
mise trust && mise install   # tools pinned in mise.toml
mise run setup               # check, build, Python environment, git hooks
```

`mise.toml` pins the tools and `mise.lock` their checksums:

| Tool | Source | Use |
|---|---|---|
| GCC 16 (g++, gfortran) | conda-forge packages, installed by mise without conda | AUTO-07p (Fortran), models (C++26) |
| CMake, Ninja | official releases | C++ and Fortran build |
| arbitre, shellcheck | official releases | Checks of the GitHub Actions workflows and the shell scripts |
| git-cliff, gh | official releases | Release version and notes, GitHub release |
| uv | official release | Python, packages, virtual environment |

uv installs Python 3.15 itself and the Python tools from `pyproject.toml` (ruff,
ty, pytest, clang-format, pre-commit, Zensical). `mise run doctor` lists any
missing system library.

The compilers take about 2 GB of disk space. CMake remembers the compiler of an
existing build directory, so after a compiler upgrade, remove `build/release` and
`build/python` before running `mise run build`.

## Tasks

| Task | Does |
|---|---|
| `mise run doctor` | Check the platform, the pinned tools and the host packages |
| `mise run setup` | `doctor`, `build`, then `hooks` |
| `mise run hooks` | Install the git hooks |
| `mise run sync` | Install Python, the Python tools and the package with its module (uv) |
| `mise run build` | Build AUTO, the model executables and C++ tests (CMake, `build/release`), then the Python environment and module (uv) |
| `mise run build:auto` | Build only AUTO and the model executables, without the C++ tests |
| `mise run test` | CTest and pytest |
| `mise run test:sanitize` | The C++ tests with AddressSanitizer, UBSan and GCC's static analyzer |
| `mise run lint` | ruff, ty, clang-format, shellcheck and arbitre checks |
| `mise run lint:commits` | Check the commit messages that are not on `origin/main` yet |
| `mise run format` | Format Python and C++ sources |
| `mise run docs` | Build this site into `site/` |
| `mise run docs:serve` | Serve this site with live reload |
| `mise run docs:figures` | Run the examples and copy their diagrams into `docs/`; run it when results change and commit the images |
| `mise run examples` | Run the examples in `examples/` and save their plots in `build/examples/plots/`; `--show` also opens them in a window |
| `mise run release` | Show the next version and its release notes |
| `mise run release:publish` | Create the GitHub release if one is due; CI on `main` only |
| `mise run check` | lint, lint:commits, test, test:sanitize, examples and docs in sequence: what CI runs |

Tasks build only what changed. AUTO and Catch2 take more than a minute, but only
the first time. After that, `mise run examples` takes about a second if only
Python changed, and about 12 seconds after a change in `cpp/include/`, most of
it for the Python module. If the checkout can be reached by several paths, for
example through a symbolic link, open its real path in the editor: the tasks use
that path too, and CMake rebuilds everything when the path changes.

`mise run` puts the pinned tools on `PATH` by itself; activating mise in the
shell is optional.

## VS Code

`.vscode/settings.json` connects the CMake Tools and Python extensions to the
pinned tools, so the Testing pane lists the C++ and the Python tests. Run
`mise run setup` before opening the folder. The first time, CMake Tools asks for
a configure preset: choose **Release** (`CMakePresets.json`), which
`mise run build` uses as well.

Running a C++ test from the pane rebuilds it first. The Python tests use the
module and the AUTO executables of the last `mise run build`.

## Commits and git hooks

Commit messages follow
[Conventional Commits](https://www.conventionalcommits.org/), for example
`feat: add the short bearing model`. `mise run setup` installs git hooks
([pre-commit](https://pre-commit.com/), `.pre-commit-config.yaml`) that run on
every commit:

- **Branch:** commits on `main` are rejected; use a feature branch and a pull
  request.
- **Commit message:** rejected if it is not a conventional commit.
- **Changed files:** ruff, ty, clang-format, shellcheck, arbitre, TOML and YAML
  syntax, whitespace, merge conflict markers and large files.

Some hooks fix the files themselves. The commit then stops, so you can review
the changes, stage them and commit again. Tests are not part of the hooks; run
`mise run check` for those. CI checks the commit messages of a pull request
again.

## Releases

Releases are automatic. After every push to `main` that passes CI,
[git-cliff](https://git-cliff.org/) derives the next version from the commits
since the last release (`cliff.toml`), and CI creates the tag and the GitHub
release with its notes:

| Commits since the last release | Release |
|---|---|
| Breaking change of any type (`feat!: ...` or a `BREAKING CHANGE:` footer) | Major, also from 0.x to 1.0.0 |
| `feat` | Minor |
| `fix`, `perf`, `revert` | Patch |
| Only `build`, `chore`, `ci`, `docs`, `refactor`, `style`, `test` | None |

The largest change decides. Commits without a release of their own appear in
the notes of the next one. The first release is 0.1.0. `mise run release` shows
what the next release would be.

The version is the git tag only. The code does not contain it, and the `0.0.0`
in `pyproject.toml` is a placeholder that packaging requires.

## Continuous integration

GitHub Actions (`.github/workflows/ci.yml`) installs mise and the tools from
`mise.lock`, then runs the same tasks in parallel jobs: `lint`;
`lint:commits` (pull requests); `setup`, `test`, `test:sanitize` and `examples`; `docs`. Pushes
to `main` also publish the site to GitHub Pages and create a release if one is
due. Apart from installing the Qt libraries, CI has no commands of its own: to
change what it does, change the task in `mise.toml`.

## Layout

| Path | Content |
|---|---|
| `cpp/include/autowhirl/` | Header-only model core |
| `cpp/auto/` | One AUTO executable per model |
| `cpp/python/` | pybind11 module `autowhirl._core` |
| `cpp/tests/` | C++ tests (Catch2, run by CTest) |
| `cmake/` | AUTO-07p and Catch2 builds |
| `src/autowhirl/` | Python package |
| `tests/` | Python tests |
| `tests/reference/` | Results of the 2014 analysis that the tests compare with |
| `examples/` | Example scripts |
| `tools/` | Scripts behind the mise tasks |
| `docs/` | This documentation |
