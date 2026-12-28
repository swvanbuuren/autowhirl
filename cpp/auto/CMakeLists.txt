# One AUTO executable per model. Python finds them in ${CMAKE_BINARY_DIR}/bin
# (see autowhirl.auto.runner).

# The names in cpp/include/autowhirl/models.hpp.
set(_models ab)
foreach(rotor sym mis)
  foreach(bearing short long hybrid)
    foreach(variant "" -balanced -contact -contact-balanced)
      list(APPEND _models ${rotor}-${bearing}${variant})
    endforeach()
  endforeach()
endforeach()

foreach(name ${_models})
  add_executable(${name} model.cpp)
  target_compile_definitions(${name} PRIVATE AUTOWHIRL_MODEL="${name}")
  target_link_libraries(${name} PRIVATE autowhirl::core auto07p::auto07p)
  set_target_properties(${name} PROPERTIES
    OUTPUT_NAME auto-${name}
    RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin
    # AUTO's main program is Fortran, but g++ links: see cmake/Auto07p.cmake.
    LINKER_LANGUAGE CXX
  )
endforeach()
