include(${PROJECT_SOURCE_DIR}/cmake/Catch2.cmake)

set(AUTOWHIRL_TEST_SOURCES
  test_ab.cpp
  test_bearings.cpp
  test_contact.cpp
  test_misaligned_rotor.cpp
  test_symmetric_rotor.cpp
  bench_kernels.cpp  # hidden, run by `mise run bench`
)
set_source_files_properties(${AUTOWHIRL_TEST_SOURCES} PROPERTIES
  COMPILE_DEFINITIONS
    AUTOWHIRL_REFERENCE_DIR="${PROJECT_SOURCE_DIR}/tests/reference"
)

add_executable(tests ${AUTOWHIRL_TEST_SOURCES})
target_link_libraries(tests PRIVATE autowhirl::core Catch2::Catch2WithMain)
catch_discover_tests(tests)

# The same tests with sanitizers and GCC's static analyzer. Built only by
# `mise run test:sanitize`; shares Catch2 with the normal tests.
add_executable(tests_sanitized EXCLUDE_FROM_ALL ${AUTOWHIRL_TEST_SOURCES})
target_link_libraries(tests_sanitized
  PRIVATE autowhirl::core Catch2::Catch2WithMain
)
set(_sanitizers
  -fsanitize=address,undefined,float-divide-by-zero
  -fno-sanitize-recover=all
)
target_compile_options(tests_sanitized
  PRIVATE -O1 -g -fanalyzer ${_sanitizers}
)
target_link_options(tests_sanitized PRIVATE ${_sanitizers})

# The kernels must stay straight-line code (dev/PLAN.md section 5).
add_library(kernels OBJECT kernels.cpp)
target_link_libraries(kernels PRIVATE autowhirl::core)
