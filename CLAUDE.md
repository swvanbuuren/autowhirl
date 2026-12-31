# autowhirl

Bifurcation analysis of a rigid rotor on journal bearings with AUTO-07p,
rebuilt from scratch: C++ for the rotor and bearing models (AUTO equation
programs and a pybind11 module), Python for everything else.

- Plan, phases and decisions: `dev/PLAN.md`. Read it before starting work.
- Run everything through mise (`mise tasks` lists them). `mise run check`
  (tests, lint, docs) must pass before a commit. Commit messages follow
  Conventional Commits; the git hooks (prek) check them, never bypass the
  hooks with `--no-verify`.
- Small commits: one for each separate change, such as a fix, a model, its study
  or its results pages, also within a phase. The release notes list only the
  titles of the commits, so a fix hidden in a `feat` commit is not in them.
- Never commit to or push `main`. Before the first commit, create a feature
  branch from an up-to-date `origin/main`, named `<type>/<topic>` (for example
  `docs/compile-time-kernels`). Push only that branch, and only when asked.
  The user creates, reviews and merges the pull request.
- Reach GitHub only through git (`fetch`, `pull`, `push`), which works when the user
  has opened the KeePassXC vault. Never use `gh`, the GitHub API or the
  credentials themselves; `.claude/settings.json` denies them. If a git command
  finds no credentials, ask the user to open the vault.
- `docs/` is the published Zensical documentation only. Internal material goes
  in `dev/`: specs in `dev/specs/`, notes and investigations in `dev/notes/`.
  Project skills go in `.claude/skills/`.
- Math first: write a model's equations on its theory page in `docs/theory/`
  before implementing it; code and tests cite those equation labels. Check
  every new or changed theory page against the literature, including
  publications that cite the sources (`documentation` skill), and record
  published values in `tests/test_theory.py`.
- Results belong in the documentation: work that produces results is finished
  only when a page in `docs/results/` (one per rotor and bearing; results
  about the method in `docs/numerics/`) shows and discusses them, each with the
  `mise run` command that reproduces it (`documentation` skill). Theory pages
  hold no results of AUTO.
- The Galerkin bearing is derived from the thesis theory and implemented
  with template metaprogramming.
- Python 3.15. Load the `python-standards` skill before writing or reviewing
  Python: it covers modern idioms and when to use a dataclass or pydantic
  (validation means pydantic). ruff and ty enforce the rest; fix findings,
  do not silence them or loosen the configuration.
- Tooling: mise for tools and tasks (`mise run <task>`), uv with
  `pyproject.toml`, ruff (single quotes, 80 columns), ty, pytest, Catch2,
  CMake, pybind11, C++26, Zensical for docs. The compilers (GCC 16) are conda-forge
  packages installed by mise; no conda itself, no conda environments and no
  system compiler packages. Python and its packages always come from uv.
- C++: load the `cpp-standards` skill before writing or reviewing C++ or
  changing compiler flags. Prefer modern language features (expansion
  statements, reflection, concepts) over hand-written template machinery; see
  `dev/PLAN.md` section 5.
- Protect the computer: compile, test and calculate only with `mise run <task>`,
  or `mise exec -- tools/limited.sh <command>`, which limit the memory. One
  heavy job at a time, and watch long ones. An unlimited compiler has frozen
  the computer (`dev/notes/kernels.md`).
- Safety before speed: initialize everything, no exceptions for a kernel.
  `tools/check_cpp.sh` and `mise run test:sanitize` must stay clean; never
  exempt code from them.
- Tests: load the `testing` skill before adding or changing a test, in C++
  (Catch2) or Python (pytest). Only necessary tests, one aspect each.
- Implement only what the plan or spec asks for, in the shortest form that is
  still easy to read.
- Platform: Debian-based Linux, x86-64 only. Do not add macOS or Windows
  support.
