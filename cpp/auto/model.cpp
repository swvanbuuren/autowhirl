// AUTO executable for the model with the name AUTOWHIRL_MODEL, which CMake
// defines.
#include <autowhirl/auto/interface.hpp>
#include <autowhirl/models.hpp>

using Model = [:autowhirl::models::find(AUTOWHIRL_MODEL):];

AUTOWHIRL_AUTO_MODEL(Model);
