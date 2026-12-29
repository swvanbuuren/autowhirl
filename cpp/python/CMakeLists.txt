find_package(Python 3.15 REQUIRED COMPONENTS Interpreter Development.Module)
find_package(pybind11 CONFIG REQUIRED)

# No link-time optimization, which pybind11 adds otherwise: GCC 16.2 cannot
# write <simd> to an LTO object ("tree code 'decltype_type' is not supported in
# LTO streams"), and a module of one source file gains nothing from it.
set(CMAKE_INTERPROCEDURAL_OPTIMIZATION OFF)
pybind11_add_module(_core module.cpp)
target_link_libraries(_core PRIVATE autowhirl::core)
target_link_options(_core PRIVATE ${AUTOWHIRL_STATIC_RUNTIME})

install(TARGETS _core LIBRARY DESTINATION autowhirl)
