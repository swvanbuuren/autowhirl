# One AUTO executable per model. Python finds them in ${CMAKE_BINARY_DIR}/bin
# (see autowhirl.auto.runner).

# The names in cpp/include/autowhirl/models.hpp.
set(_models ab)
foreach(rotor sym mis)
  foreach(bearing short long hybrid galerkin)
    foreach(variant "" -balanced -contact -contact-balanced)
      list(APPEND _models ${rotor}-${bearing}${variant})
    endforeach()
  endforeach()
endforeach()

foreach(variant "" -balanced -contact -contact-balanced)
  list(APPEND _models mis-galerkin-tilted${variant})
endforeach()

function(add_model name)
  add_executable(${name} ${ARGN} model.cpp)
  target_compile_definitions(${name} PRIVATE AUTOWHIRL_MODEL="${name}")
  target_link_libraries(${name} PRIVATE autowhirl::core auto07p::auto07p)
  set_target_properties(${name} PROPERTIES
    OUTPUT_NAME auto-${name}
    RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin
    # AUTO's main program is Fortran, but g++ links: see cmake/Auto07p.cmake.
    LINKER_LANGUAGE CXX
  )
endfunction()

foreach(name ${_models})
  add_model(${name})
endforeach()

# Other numbers of harmonics and axial functions, for studies/galerkin_size.py.
add_custom_target(galerkin-sizes)
foreach(size 12-4 16-4 20-4 24-2 24-3 24-4 32-6)
  foreach(name sym-galerkin sym-galerkin-balanced)
    add_model(${name}-${size} EXCLUDE_FROM_ALL)
    set_target_properties(${name}-${size} PROPERTIES
      OUTPUT_NAME auto-${name}
      RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/galerkin-sizes/${size}
    )
    add_dependencies(galerkin-sizes ${name}-${size})
  endforeach()
endforeach()
