// Reads the reference data in tests/reference/.
#pragma once

#include <array>
#include <fstream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

// The rows of a CSV file with N numbers in each row, without the header.
template <std::size_t N>
std::vector<std::array<double, N>> read_reference(const std::string &name) {
  std::ifstream file(AUTOWHIRL_REFERENCE_DIR "/" + name);
  std::vector<std::array<double, N>> rows;
  std::string line;
  std::getline(file, line);
  while (std::getline(file, line)) {
    std::istringstream cells(line);
    std::array<double, N> row{};
    for (std::string cell; double &value : row) {
      std::getline(cells, cell, ',');
      value = std::stod(cell);
    }
    rows.push_back(row);
  }
  if (rows.empty())
    throw std::runtime_error("no reference data in " + name);
  return rows;
}
