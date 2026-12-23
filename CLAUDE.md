# autowhirl

Bifurcation analysis of a rigid rotor on journal bearings with AUTO-07p,
rebuilt from scratch: C++ for the rotor and bearing models (AUTO equation
programs and a pybind11 module), Python for everything else.

- Plan, phases and decisions: `dev/PLAN.md`. Read it before starting work.
- Run everything through mise (`mise tasks` lists them). `mise run check`
  (tests, lint, docs) must pass before a commit. Commit messages follow
  Conventional Commits; the pre-commit hooks check them, never bypass the
  hooks with `--no-verify`.
- `docs/` is the published Zensical documentation only. Internal material goes
  in `dev/`: specs in `dev/specs/`, notes and investigations in `dev/notes/`.
  Project skills go in `.claude/skills/`.
- Math first: write a model's equations on its theory page in `docs/theory/`
  before implementing it; code and tests cite those equation labels.
- `archive/` holds the 2014 code, results and the thesis. It is git-ignored and
  read-only: use it as reference, never import from it or edit it. Tests use
  data extracted into `tests/reference/`.
- The Galerkin bearing is derived from the thesis theory and implemented
  with template metaprogramming.
- Python 3.15. Load the `python-standards` skill before writing or reviewing
  Python: it covers modern idioms and when to use a dataclass or pydantic
  (validation means pydantic). ruff and ty enforce the rest; fix findings,
  do not silence them or loosen the configuration.
- Tooling: mise for tools and tasks (`mise run <task>`), uv with
  `pyproject.toml`, ruff (single quotes, 80 columns), ty, pytest, CMake,
  pybind11, C++20, Zensical for docs. Compilers (xPack GCC) also come from
  mise; no conda and no system compiler packages.
- Platform: Debian-based Linux, x86-64 only. Do not add macOS or Windows
  support.
