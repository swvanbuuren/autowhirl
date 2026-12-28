# One AUTO executable per model. Python finds them in ${CMAKE_BINARY_DIR}/bin
# (see autowhirl.auto.runner).

function(autowhirl_add_auto_model name source)
  add_executable(${name} ${source})
  target_link_libraries(${name} PRIVATE autowhirl::core auto07p::auto07p)
  set_target_properties(${name} PROPERTIES
    OUTPUT_NAME auto-${name}
    RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin
    # AUTO's main program is Fortran, but g++ links: see cmake/Auto07p.cmake.
    LINKER_LANGUAGE CXX
  )
endfunction()

autowhirl_add_auto_model(ab ab.cpp)
autowhirl_add_auto_model(sym-short sym_short.cpp)
autowhirl_add_auto_model(sym-short-balanced sym_short_balanced.cpp)
