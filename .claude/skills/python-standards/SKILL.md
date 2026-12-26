---
name: python-standards
description: Python standards for this repository. Use before writing, changing or reviewing any Python file (src/, tests/, examples/, tools/), and when choosing how to model data (dataclass, pydantic, enum, TypedDict) or adding a Python dependency.
---

# Python standards

Target Python 3.15 (`requires-python = ">=3.15"`). Write code that a
reader who knows modern Python finds obvious: small functions, precise types,
immutable values and errors that say what went wrong.

## What the tools already enforce

`mise run lint` runs ruff (the rule families in `pyproject.toml`: PEP 8,
Google docstrings (PEP 257), pyupgrade for 3.15, annotations, bugbear,
simplify, pathlib, NumPy, refurb, pytest style and more) and ty (types). Do
not repeat those rules by hand; follow the error. Rules for the linter:

- Fix the cause; do not silence it. A suppression must name the rule and
  say why: `# noqa: rule-name (reason)`, `# ty: ignore[rule]  # reason`.
  ty reports unused ignores as errors.
- Do not change the ruff or ty configuration to make code pass. If a rule is
  wrong for the whole project, propose the change to the user.
- `mise run format` before `mise run check`; `check` must pass before a
  commit.

The rest of this file is what a linter cannot judge.

## Scope and length

- Implement only what the plan or spec asks for. No speculative options,
  parameters, hooks, fallbacks or compatibility code. Propose an extra
  feature; do not add it.
- Write the shortest code that a reader still understands at first sight. If
  the two conflict, readability wins: no dense one-liners.
- No helper, class or module with a single use, unless it makes the caller
  clearer. Three similar lines are better than an early abstraction.
- Remove code that a change makes unused, in the same change.
- Before you finish, read the diff once with only one question: what can go?

## Modern Python: use it

- **Typing:** `X | None`, built-in generics (`list[int]`), `type` aliases
  (`type Real = float`), generic syntax (`def first[T](xs: Sequence[T]) -> T`,
  `class Stack[T]:`), `typing.Self`, `Literal`, `Annotated`. Annotations are
  evaluated lazily (PEP 649), so never write `from __future__ import
  annotations` or string annotations for forward references.
- **Parameters abstract, results concrete:** accept `Sequence`, `Mapping`,
  `Iterable` from `collections.abc`; return `list`, `tuple`, `dict`.
- **Constant mappings** are `frozendict({...})` (3.15 built-in); constant sets
  are `frozenset`; constant sequences are tuples.
- **`match`** for dispatch on the shape or type of a value; `if`/`elif` for
  plain conditions.
- **`lazy import`** (3.15) for heavy modules that only some code paths need,
  such as plotting (mlpyqtgraph, Qt) inside the library. Not for numpy or the
  standard library.
- **Comprehensions** over `map`/`filter` with lambdas; `[*row for row in rows]`
  to flatten (3.15); generators when the result is consumed once.
- **Standard library first:** `itertools` (`pairwise`, `batched`, `chain`),
  `functools` (`cache`, `cached_property`, `partial`), `pathlib`, `enum`,
  `contextlib`, `tomllib`, `warnings.deprecated`.
- No `os.path`, no `%` or `.format()` formatting, no `typing.List`/`Optional`/
  `Union`, no `TypeVar` where generic syntax works.

## Modelling data: choose the lightest type that is safe

| Situation | Use |
|---|---|
| A closed set of names (bearing type, point type) | `enum.StrEnum` or `enum.Enum` |
| A record our own code builds from data it has already checked, with no rules beyond the field types (parsed branch rows, run results) | `@dataclass(frozen=True, slots=True, kw_only=True)` |
| Such a record holding NumPy arrays | the same dataclass with `eq=False` (`==` on arrays returns an array, not a bool) |
| Anything that needs validation: input from users, study TOML files, CLI, JSON, environment; constraints on values (ranges, lengths, allowed keys); coercion; checks across fields; reading or writing a serialised format | `pydantic.BaseModel` |
| Typing a dict whose shape is fixed by someone else and that we pass through unchanged | `typing.TypedDict` |

Switch from a dataclass to pydantic as soon as validation appears. The signals
are a `__post_init__` that checks values, `isinstance` chains, hand-written
`raise TypeError`/`ValueError` for input, a `Mapping` subclass used as a
config object, or a `from_dict`/`to_dict` pair. Do not hand-write what
pydantic does.

pydantic conventions:

- `model_config = ConfigDict(extra='forbid', frozen=True)`: typos fail, values
  do not change after validation.
- Strict scalars where coercion would hide mistakes:
  `Annotated[int, Strict()]` rejects `True` and `'3'`.
- Constraints in the type: `Annotated[float, Field(gt=0)]`, not in a
  validator. Use `field_validator` / `model_validator` only for rules a type
  cannot express, such as one field depending on another.
- Let `pydantic.ValidationError` propagate; do not wrap it in a custom
  exception.
- Copies with changes go through validation:
  `model_validate(self.model_dump(exclude_unset=True) | changes)`, not
  `model_copy(update=...)`, which skips it.
- NumPy arrays stay out of pydantic models. If a validated model needs
  arrays, validate the scalar settings with pydantic and keep the arrays in a
  dataclass next to it.

Example in this repository: `autowhirl.auto.Constants` (pydantic: validated
user input written to a file) and `autowhirl.branch.Branch` (dataclass: arrays
parsed from AUTO's output).

## Functions and APIs

- Options after a `*` are keyword-only. Never a positional boolean (ruff
  `FBT`); prefer an enum when a flag selects between behaviours.
- Immutable by default: tuples, frozen dataclasses and models, `frozendict`.
  Do not mutate arguments.
- Numerical code is pure: inputs in, arrays out. File and process side effects
  stay in `auto/runner.py`, study and CLI code.
- No module-level mutable state and no `global`.
- A module has one job, stated in its docstring. Private helpers start with
  `_`; the public API of a package is listed in its `__init__.py` `__all__`.
- Physical meaning goes in names and docstrings: `eccentricity`, not `e`,
  except where a name matches a symbol on a theory page; then cite the
  equation label (`eq:short-bearing-force`) in the docstring.
- AUTO's own names keep AUTO's spelling (`NDIM`, `PAR(1)`, `fort.7`), even
  where PEP 8 would differ.

## Errors

- Raise the most specific built-in exception, or the subsystem's own
  (`AutoError`) for failures of external programs. Messages say what failed
  and with which value or path.
- `raise ... from error` when translating an exception; never a bare `except`
  or `except Exception` that swallows the error.
- Validate at the boundary (pydantic, file readers); trust values inside.
- Do not catch an exception only to log and re-raise it.

## NumPy and speed

- Vectorise; a Python loop over points or time steps is a bug unless the
  loop body is a call into C++ or the loop is over a handful of items.
- Explicit dtypes on creation, `npt.NDArray[np.float64]` in signatures,
  `np.random.default_rng(seed)` for randomness.
- Force and right-hand-side evaluations belong in C++ (pybind11), not in
  Python.

## Files and processes

- `pathlib.Path` everywhere; functions take `Path`, not `str`.
- `encoding='utf-8'` on every text read and write (ruff enforces it).
- `subprocess.run([...], check=..., timeout=...)` with a list, never
  `shell=True`.
- Temporary files in `tempfile` directories or pytest's `tmp_path`.

## Dependencies

- Standard library first, then what is already a dependency (numpy,
  pydantic). A new, modern package is welcome if it replaces a real amount of
  our own code; propose it with that argument and ask before adding it.
- `uv add <package>` (or `uv add --group dev`), lower-bound pins (`>=x.y`),
  `uv.lock` committed. Check that the package has wheels for CPython 3.15 on
  manylinux x86-64.

## Before you finish

1. Types precise, no new `Any` without reason.
2. Data types chosen per the table above.
3. Public functions and classes have Google-style docstrings.
4. Nothing outside the request was added.
5. Tests follow the `testing` skill.
6. `mise run check` passes.
