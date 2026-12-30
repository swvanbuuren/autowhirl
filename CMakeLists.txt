cmake_minimum_required(VERSION 3.28...4.5)

project(autowhirl
  DESCRIPTION "Rotor-bearing bifurcation analysis with AUTO-07p"
  LANGUAGES CXX
)

option(AUTOWHIRL_BUILD_AUTO "Build AUTO-07p and the model executables" ON)
option(AUTOWHIRL_BUILD_PYTHON "Build the pybind11 module" OFF)
option(AUTOWHIRL_BUILD_TESTS "Build the C++ tests" ON)

set(CMAKE_CXX_STANDARD 26)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
  set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()

# Programs and modules are built with the GCC pinned by mise. Link its
# runtime libraries statically, so they run without that GCC on the library
# path and do not clash with the libraries Python has already loaded.
set(AUTOWHIRL_STATIC_RUNTIME -static-libgcc -static-libstdc++)

# Header-only model core, shared by the AUTO executables and the Python
# module.
add_library(autowhirl_core INTERFACE)
add_library(autowhirl::core ALIAS autowhirl_core)
target_include_directories(autowhirl_core INTERFACE
  ${CMAKE_CURRENT_SOURCE_DIR}/cpp/include
)
target_compile_options(autowhirl_core INTERFACE
  -Wall -Wextra -Wpedantic -Werror
  -Wconversion -Wsign-conversion -Wdouble-promotion -Wold-style-cast
  -Wuseless-cast -Wshadow -Wnon-virtual-dtor -Wnull-dereference
  -Wduplicated-cond -Wlogical-op -Wformat=2
  # GCC 16 has C++26 reflection only with this flag.
  -freflection
)
# With AVX2 and FMA the film of a tilted journal is calculated 2.4 times faster
# (dev/notes/kernels.md). The programs run only where they are built, so the CPU
# of this computer decides.
include(CheckCXXSourceRuns)
check_cxx_source_runs(
  "int main() { return __builtin_cpu_supports(\"x86-64-v3\") ? 0 : 1; }"
  AUTOWHIRL_CPU_HAS_AVX2
)
if(AUTOWHIRL_CPU_HAS_AVX2)
  target_compile_options(autowhirl_core INTERFACE -march=x86-64-v3)
endif()
# Bounds and precondition checks in the standard library, also in release
# builds. Checks on constant indices into fixed-size spans and arrays are
# removed by the compiler.
target_compile_definitions(autowhirl_core INTERFACE _GLIBCXX_ASSERTIONS)

if(AUTOWHIRL_BUILD_AUTO)
  enable_language(Fortran)
  include(cmake/Auto07p.cmake)
  add_subdirectory(cpp/auto)
endif()

if(AUTOWHIRL_BUILD_PYTHON)
  add_subdirectory(cpp/python)
endif()

if(AUTOWHIRL_BUILD_TESTS)
  enable_testing()
  add_subdirectory(cpp/tests)
endif()
