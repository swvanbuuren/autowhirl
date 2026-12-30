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

# Other sizes of the Galerkin bearings, in a directory for each size.
function(add_sizes target model)
  add_custom_target(${target})
  foreach(size ${ARGN})
    foreach(name ${model} ${model}-balanced)
      add_model(${name}-${size} EXCLUDE_FROM_ALL)
      set_target_properties(${name}-${size} PROPERTIES
        OUTPUT_NAME auto-${name}
        RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/${target}/${size}
      )
      add_dependencies(${target} ${name}-${size})
    endforeach()
  endforeach()
endfunction()

# Harmonics and axial functions, for studies/galerkin_size.py.
add_sizes(galerkin-sizes sym-galerkin 12-4 16-4 20-4 24-2 24-3 24-4 32-6)

# Harmonics, axial functions and cross-sections, for studies/tilted_size.py.
add_sizes(tilted-sizes mis-galerkin-tilted-contact
  12-8-8 16-6-8 16-8-6 16-8-8 16-10-8 20-8-8 24-12-12
)
