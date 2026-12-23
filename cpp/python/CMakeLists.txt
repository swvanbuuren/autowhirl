find_package(Python 3.15 REQUIRED COMPONENTS Interpreter Development.Module)
find_package(pybind11 CONFIG REQUIRED)

pybind11_add_module(_core module.cpp)
target_link_libraries(_core PRIVATE autowhirl::core)
target_link_options(_core PRIVATE ${AUTOWHIRL_STATIC_RUNTIME})

install(TARGETS _core LIBRARY DESTINATION autowhirl)
