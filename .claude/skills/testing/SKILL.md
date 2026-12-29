---
name: testing
description: How to test in this repository, in C++ (Catch2) and Python (pytest). Use before adding, changing, reviewing or removing any test in cpp/tests/ or tests/, and when deciding whether something needs a test.
---

# Testing

As many tests as required, as few as possible. Every test costs reading and
maintenance, so it must earn its place.

## Is the test needed?

Name a realistic bug that this test would catch and no other test does. If
there is none, do not write it.

- **Test:** results against theory or reference data, limits and singular
  states, rules a user relies on, and each fixed bug.
- **Do not test:** the language, a library, the compiler or type checker,
  trivial code, private helpers that a public function already covers, or
  exact wording of messages.
- **Not twice:** test behavior in the language that implements it. Python
  tests of C++ code check only the binding, not the equations again.
- There is no coverage target.

## What a test looks like

- **One aspect per test.** Several assertions are fine if they describe the
  same aspect, such as the components of one force. The name states the
  expected behavior.
- **Prepare, act, check,** in that order and short enough to read at a glance.
  No branches or loops around assertions.
- **Every parametrized case differs in kind:** another limit, regime or rule,
  not another number. Do not multiply parameter lists without a reason.
- **Independent expectation:** an analytical value, another method or
  reference data. Never a copy of the implementation or its earlier output.
- **Every tolerance has a reason** (rounding, truncation, reference data).
  Relative by default, absolute around zero. Never widen one just to pass.
- **Deterministic and fast:** fixed inputs or a fixed seed, no network, no
  dependence on other tests. A test that fails sometimes is a bug to explain.
- **See it fail.** Before you trust a new test, break the code briefly and
  check that the test notices.

Prefer a plain function over a fixture, and a fixture over a class. No test
frameworks of our own.

## C++: Catch2, `cpp/tests/`

- One file per model or component, `test_<name>.cpp`, listed in
  `cpp/tests/CMakeLists.txt`. The same files are built with sanitizers. A new
  model is also added to `analyze.cpp` for the static analyzer.
- `static_assert` for everything known at compile time; it needs no test case.
- `CHECK_THAT(x, WithinRel(expected, tol))`, `WithinAbs` around zero. `CHECK`
  by default, `REQUIRE` only if the rest makes no sense after a failure.
- `TEMPLATE_TEST_CASE` for a rule that several models share; `GENERATE` over a
  fixed grid of states that includes the singular ones and those near the
  wall.
- The checks each kernel needs are in `dev/PLAN.md` section 5.
- Benchmarks (`BENCHMARK`) are not tests: tag them `[.benchmark]`, so they
  run only on request.

## Python: pytest, `tests/`

- Plain functions in `tests/test_<module>.py`, with `tmp_path` for files. No
  classes and no pytest plugins.
- `pytest.approx` for numbers, `np.testing.assert_allclose` for arrays.
- `pytest.raises(Error, match=...)` with the part of the message that
  identifies the problem.
- Share an expensive AUTO run through a module-scoped fixture.
- No mocks: run the real executable or read a small real file.
- Reference data comes from `tests/reference/`.
