// All models by name, for the AUTO executables, the Python module and the
// tests.
#pragma once

#include <array>
#include <meta>
#include <string_view>

#include <autowhirl/bearings/hybrid.hpp>
#include <autowhirl/bearings/long.hpp>
#include <autowhirl/bearings/short.hpp>
#include <autowhirl/contact/asperity.hpp>
#include <autowhirl/models/ab.hpp>
#include <autowhirl/rotors/misaligned.hpp>
#include <autowhirl/rotors/symmetric.hpp>

namespace autowhirl::models {

template <class Bearing>
using Symmetric = rotors::SymmetricRotor<Bearing, contact::NoContact, true>;
template <class Bearing>
using SymmetricBalanced =
    rotors::SymmetricRotor<Bearing, contact::NoContact, false>;
template <class Bearing>
using SymmetricContact =
    rotors::SymmetricRotor<Bearing, contact::AsperityContact, true>;
template <class Bearing>
using SymmetricContactBalanced =
    rotors::SymmetricRotor<Bearing, contact::AsperityContact, false>;

template <class Bearing>
using Misaligned = rotors::MisalignedRotor<Bearing, contact::NoContact, true>;
template <class Bearing>
using MisalignedBalanced =
    rotors::MisalignedRotor<Bearing, contact::NoContact, false>;
template <class Bearing>
using MisalignedContact =
    rotors::MisalignedRotor<Bearing, contact::AsperityContact, true>;
template <class Bearing>
using MisalignedContactBalanced =
    rotors::MisalignedRotor<Bearing, contact::AsperityContact, false>;

struct Model {
  std::string_view name;
  std::meta::info type;
};

inline constexpr std::array all{
    Model{"ab", ^^AB},
    Model{"sym-short", ^^Symmetric<bearings::ShortBearing>},
    Model{"sym-short-balanced", ^^SymmetricBalanced<bearings::ShortBearing>},
    Model{"sym-short-contact", ^^SymmetricContact<bearings::ShortBearing>},
    Model{"sym-short-contact-balanced",
          ^^SymmetricContactBalanced<bearings::ShortBearing>},
    Model{"sym-long", ^^Symmetric<bearings::LongBearing>},
    Model{"sym-long-balanced", ^^SymmetricBalanced<bearings::LongBearing>},
    Model{"sym-long-contact", ^^SymmetricContact<bearings::LongBearing>},
    Model{"sym-long-contact-balanced",
          ^^SymmetricContactBalanced<bearings::LongBearing>},
    Model{"sym-hybrid", ^^Symmetric<bearings::HybridBearing>},
    Model{"sym-hybrid-balanced", ^^SymmetricBalanced<bearings::HybridBearing>},
    Model{"sym-hybrid-contact", ^^SymmetricContact<bearings::HybridBearing>},
    Model{"sym-hybrid-contact-balanced",
          ^^SymmetricContactBalanced<bearings::HybridBearing>},
    Model{"mis-short", ^^Misaligned<bearings::ShortBearing>},
    Model{"mis-short-balanced", ^^MisalignedBalanced<bearings::ShortBearing>},
    Model{"mis-short-contact", ^^MisalignedContact<bearings::ShortBearing>},
    Model{"mis-short-contact-balanced",
          ^^MisalignedContactBalanced<bearings::ShortBearing>},
    Model{"mis-long", ^^Misaligned<bearings::LongBearing>},
    Model{"mis-long-balanced", ^^MisalignedBalanced<bearings::LongBearing>},
    Model{"mis-long-contact", ^^MisalignedContact<bearings::LongBearing>},
    Model{"mis-long-contact-balanced",
          ^^MisalignedContactBalanced<bearings::LongBearing>},
    Model{"mis-hybrid", ^^Misaligned<bearings::HybridBearing>},
    Model{"mis-hybrid-balanced", ^^MisalignedBalanced<bearings::HybridBearing>},
    Model{"mis-hybrid-contact", ^^MisalignedContact<bearings::HybridBearing>},
    Model{"mis-hybrid-contact-balanced",
          ^^MisalignedContactBalanced<bearings::HybridBearing>},
};

// The type of a model; an unknown name does not compile.
consteval std::meta::info find(std::string_view name) {
  for (const auto &model : all)
    if (model.name == name)
      return model.type;
  throw "unknown model";
}

} // namespace autowhirl::models
