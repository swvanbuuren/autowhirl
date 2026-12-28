// Matrix view in the layout of AUTO-07p.
#pragma once

#include <cstddef>
#include <mdspan>

namespace autowhirl {

// Stored column by column; element (i, j) is m[i, j].
template <std::size_t Rows, std::size_t Cols>
using Columns = std::mdspan<double, std::extents<std::size_t, Rows, Cols>,
                            std::layout_left>;

} // namespace autowhirl
