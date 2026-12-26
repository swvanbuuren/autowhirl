# AUTO-07p, built from source at a pinned commit.
#
# Only the Fortran library is built: the continuation code, BLAS/LAPACK and
# the C interface (user_c.f90). AUTO's configure script, Python package and
# GUI are not used. Each model executable links this library and provides the
# `user` function table (see cpp/include/autowhirl/auto/interface.hpp).

include(FetchContent)

set(AUTOWHIRL_AUTO_COMMIT 44cc1c42a888179bdbd608a40613caee9cbc4675)
FetchContent_Declare(auto07p
  URL https://github.com/auto-07p/auto-07p/archive/${AUTOWHIRL_AUTO_COMMIT}.tar.gz
  URL_HASH SHA256=affa1b2ed7d712322ec8afc5f037589daefe78dc2f204ccfaf4aaacb68c9ba6a
  DOWNLOAD_EXTRACT_TIMESTAMP TRUE
  # AUTO has no CMake build of its own: only download it.
  SOURCE_SUBDIR no-cmake-build
)
FetchContent_MakeAvailable(auto07p)

set(_auto_src ${auto07p_SOURCE_DIR}/src)
add_library(auto07p STATIC
  ${_auto_src}/auto_constants.f90
  ${_auto_src}/nompi.f90
  ${_auto_src}/mesh.f90
  ${_auto_src}/support.f90
  ${_auto_src}/f2003.f90
  ${_auto_src}/io.f90
  ${_auto_src}/interfaces.f90
  ${_auto_src}/solvebv.f90
  ${_auto_src}/ae.f90
  ${_auto_src}/bvp.f90
  ${_auto_src}/toolboxae.f90
  ${_auto_src}/toolboxbv.f90
  ${_auto_src}/floquet.f90
  ${_auto_src}/homcont.f90
  ${_auto_src}/equilibrium.f90
  ${_auto_src}/maps.f90
  ${_auto_src}/optimization.f90
  ${_auto_src}/parabolic.f90
  ${_auto_src}/periodic.f90
  ${_auto_src}/timeint.f90
  ${_auto_src}/main.f90
  ${_auto_src}/user_c.f90
  ${_auto_src}/blas.f
  ${_auto_src}/lapack.f
)
add_library(auto07p::auto07p ALIAS auto07p)
set_target_properties(auto07p PROPERTIES
  Fortran_MODULE_DIRECTORY ${CMAKE_CURRENT_BINARY_DIR}/auto07p_modules
)
target_include_directories(auto07p PRIVATE ${auto07p_SOURCE_DIR}/include)
# Third-party code: no warnings; -O2 (AUTO itself defaults to -O).
target_compile_options(auto07p PRIVATE -w -O2)

# Executables are linked by g++ (it honours -static-libstdc++). CMake would
# add the Fortran runtime as shared libraries; link the static archives of
# the pinned GCC instead, so nothing of it is needed at run time. They are
# named by their full path: g++ and gfortran are installed in separate
# directories, and gfortran's search path would give g++ the wrong libm.
set(CMAKE_Fortran_IMPLICIT_LINK_LIBRARIES "")
set(CMAKE_Fortran_IMPLICIT_LINK_DIRECTORIES "")
foreach(_lib IN ITEMS gfortran quadmath)
  execute_process(
    COMMAND ${CMAKE_Fortran_COMPILER} -print-file-name=lib${_lib}.a
    OUTPUT_VARIABLE _archive
    OUTPUT_STRIP_TRAILING_WHITESPACE
    COMMAND_ERROR_IS_FATAL ANY
  )
  # GCC prints the bare name if it cannot find the file.
  if(NOT IS_ABSOLUTE "${_archive}")
    message(FATAL_ERROR "${CMAKE_Fortran_COMPILER} has no lib${_lib}.a")
  endif()
  target_link_libraries(auto07p INTERFACE ${_archive})
endforeach()
target_link_libraries(auto07p INTERFACE m)
target_link_options(auto07p INTERFACE ${AUTOWHIRL_STATIC_RUNTIME})
