---
name: cpp-standards
description: C++ standards for this repository - safe, efficient, modern C++26. Use before writing, changing or reviewing any C++ file (cpp/), the CMake files or compiler flags, and when investigating a crash, a sanitizer report or a wrong number from C++ code.
---

# C++ standards

C++26 as implemented by the pinned GCC 16. The rules follow the
[C++ Core Guidelines](https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines)
and [Making C++ safer](https://undo.io/resources/making-cpp-safer/).
`dev/PLAN.md` section 5 holds the design of the model core and the language
features to prefer; read it before working on a model.

## What the build already enforces

| Check | Where |
|---|---|
| Strict warnings, all of them errors | `autowhirl_core` in `CMakeLists.txt` |
| Bounds and precondition checks in the standard library, also in release builds (`_GLIBCXX_ASSERTIONS`) | `autowhirl_core` |
| AddressSanitizer, UBSan with division by zero, `-fanalyzer` | `mise run test:sanitize` |
| Format | `mise run format` |

- Fix the cause. Never silence a warning with a cast that hides a real
  conversion, and never remove a flag. If a flag is wrong for the whole
  project, propose the change to the user.
- clang-tidy and cppcheck are not used: they cannot parse reflection.
- ThreadSanitizer is not used: there are no threads. Add it with the first
  one.

## Safety

- **Ownership:** values, `std::array` and `std::span`. No `new`, `delete`,
  `malloc`, owning raw pointer or C array. A resource that needs cleanup gets
  an RAII type.
- **Raw pointers** occur only at the AUTO interface
  (`auto/interface.hpp`). Convert them to a span there, once.
- **Sizes in the type:** `std::span<const T, N>`, not a dynamic span or a
  pointer with a length. A wrong size then fails to compile, and the compiler
  removes the bounds check on a constant index.
- **Bounds checks stay on.** Avoid one only in a kernel where a measurement
  shows its cost, and then through constant indices, not `data()[i]`.
- **Initialize every variable** at its definition; `const` or `constexpr` by
  default.
- **Lifetimes:** never return or store a span or reference to a local or a
  temporary.
- **No undefined behavior for speed:** no `reinterpret_cast`, `const_cast`,
  union punning (`std::bit_cast` instead) or `-ffast-math`.
- **Invalid input** is rejected in Python. Turn what can be checked during
  compilation into a concept, `requires` or `static_assert`.

## Efficiency

- Move work to compile time (`constexpr`, `consteval`, `template for`).
- No heap allocation, virtual call, `std::function` or exception in a
  right-hand side or kernel.
- Write the numerically stable form from the theory page and cite its equation
  label. Do not rearrange it for speed without repeating the accuracy checks.
- Measure before and after an optimization, and keep it only if it helps.

## Style

- Implement only what the plan or spec asks for: no unused options,
  parameters, overloads or extension points.
- The shortest code that still reads clearly. If the two conflict, readability
  wins.
- A language feature before a template trick: concepts, not `enable_if`;
  `if constexpr`, not tag dispatch; `this auto`, not CRTP; `template for`, not
  `index_sequence`. No macros, except where AUTO or pybind11 needs one.
- Names say the physical meaning, or match the symbol on the theory page.
- Comments say why, with units and valid range where they matter.

## Bugs

- Find the root cause. A change that makes the symptom disappear without an
  explanation is not a fix.
- Reproduce with a test, then run `mise run test:sanitize`. A sanitizer report
  is a bug until proven otherwise, and so is a test that fails only sometimes.
- If that is not enough, suggest recording the failure with `rr` and stepping
  backwards from it.

## Before you finish

1. You can explain every line, including generated ones.
2. Tests follow the `testing` skill.
3. `mise run check` passes; it includes the sanitizers.
