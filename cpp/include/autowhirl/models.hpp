// All models by name, for the AUTO executables, the Python module and the
// tests.
#pragma once

#include <array>
#include <meta>
#include <string_view>

#include <autowhirl/bearings/galerkin.hpp>
#include <autowhirl/bearings/hybrid.hpp>
#include <autowhirl/bearings/long.hpp>
#include <autowhirl/bearings/short.hpp>
#include <autowhirl/bearings/tilted.hpp>
#include <autowhirl/contact/asperity.hpp>
#include <autowhirl/contact/tilted.hpp>
#include <autowhirl/models/ab.hpp>
#include <autowhirl/rotors/misaligned.hpp>
#include <autowhirl/rotors/symmetric.hpp>
#include <autowhirl/rotors/tilted.hpp>

namespace autowhirl::models {

// Harmonics and axial functions, chosen in docs/numerics/accuracy.md.
using Galerkin = bearings::GalerkinBearing<24, 4>;

// Harmonics, axial functions and cross-sections for a journal that tilts within
// its bearing, chosen in docs/numerics/accuracy.md.
using TiltedGalerkin = bearings::TiltedGalerkinBearing<16, 8, 8>;
using TiltedContact = contact::TiltedContact<8>;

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
using Misaligned = rotors::MisalignedRotor<
    rotors::ParallelJournals<Bearing, contact::NoContact>, true>;
template <class Bearing>
using MisalignedBalanced = rotors::MisalignedRotor<
    rotors::ParallelJournals<Bearing, contact::NoContact>, false>;
template <class Bearing>
using MisalignedContact = rotors::MisalignedRotor<
    rotors::ParallelJournals<Bearing, contact::AsperityContact>, true>;
template <class Bearing>
using MisalignedContactBalanced = rotors::MisalignedRotor<
    rotors::ParallelJournals<Bearing, contact::AsperityContact>, false>;

template <class Contact, bool Unbalanced>
using MisalignedTilted =
    rotors::MisalignedRotor<rotors::TiltedJournals<TiltedGalerkin, Contact>,
                            Unbalanced>;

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
    Model{"sym-galerkin", ^^Symmetric<Galerkin>},
    Model{"sym-galerkin-balanced", ^^SymmetricBalanced<Galerkin>},
    Model{"sym-galerkin-contact", ^^SymmetricContact<Galerkin>},
    Model{"sym-galerkin-contact-balanced",
          ^^SymmetricContactBalanced<Galerkin>},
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
    Model{"mis-galerkin", ^^Misaligned<Galerkin>},
    Model{"mis-galerkin-balanced", ^^MisalignedBalanced<Galerkin>},
    Model{"mis-galerkin-contact", ^^MisalignedContact<Galerkin>},
    Model{"mis-galerkin-contact-balanced",
          ^^MisalignedContactBalanced<Galerkin>},
    Model{"mis-galerkin-tilted", ^^MisalignedTilted<contact::NoContact, true>},
    Model{"mis-galerkin-tilted-balanced",
          ^^MisalignedTilted<contact::NoContact, false>},
    Model{"mis-galerkin-tilted-contact",
          ^^MisalignedTilted<TiltedContact, true>},
    Model{"mis-galerkin-tilted-contact-balanced",
          ^^MisalignedTilted<TiltedContact, false>},
};

// Other sizes of the Galerkin bearing, for studies/galerkin_size.py.
inline constexpr std::array galerkin_sizes{
    Model{"sym-galerkin-12-4", ^^Symmetric<bearings::GalerkinBearing<12, 4>>},
    Model{"sym-galerkin-balanced-12-4",
          ^^SymmetricBalanced<bearings::GalerkinBearing<12, 4>>},
    Model{"sym-galerkin-16-4", ^^Symmetric<bearings::GalerkinBearing<16, 4>>},
    Model{"sym-galerkin-balanced-16-4",
          ^^SymmetricBalanced<bearings::GalerkinBearing<16, 4>>},
    Model{"sym-galerkin-20-4", ^^Symmetric<bearings::GalerkinBearing<20, 4>>},
    Model{"sym-galerkin-balanced-20-4",
          ^^SymmetricBalanced<bearings::GalerkinBearing<20, 4>>},
    Model{"sym-galerkin-24-2", ^^Symmetric<bearings::GalerkinBearing<24, 2>>},
    Model{"sym-galerkin-balanced-24-2",
          ^^SymmetricBalanced<bearings::GalerkinBearing<24, 2>>},
    Model{"sym-galerkin-24-3", ^^Symmetric<bearings::GalerkinBearing<24, 3>>},
    Model{"sym-galerkin-balanced-24-3",
          ^^SymmetricBalanced<bearings::GalerkinBearing<24, 3>>},
    Model{"sym-galerkin-24-4", ^^Symmetric<bearings::GalerkinBearing<24, 4>>},
    Model{"sym-galerkin-balanced-24-4",
          ^^SymmetricBalanced<bearings::GalerkinBearing<24, 4>>},
    Model{"sym-galerkin-32-6", ^^Symmetric<bearings::GalerkinBearing<32, 6>>},
    Model{"sym-galerkin-balanced-32-6",
          ^^SymmetricBalanced<bearings::GalerkinBearing<32, 6>>},
};

// Other sizes for a tilted journal, for studies/tilted_size.py.
template <std::size_t N, std::size_t M, std::size_t K, bool Unbalanced>
using TiltedSize = rotors::MisalignedRotor<
    rotors::TiltedJournals<bearings::TiltedGalerkinBearing<N, M, K>,
                           contact::TiltedContact<K>>,
    Unbalanced>;

inline constexpr std::array tilted_sizes{
    Model{"mis-galerkin-tilted-contact-12-8-8", ^^TiltedSize<12, 8, 8, true>},
    Model{"mis-galerkin-tilted-contact-balanced-12-8-8",
          ^^TiltedSize<12, 8, 8, false>},
    Model{"mis-galerkin-tilted-contact-16-6-8", ^^TiltedSize<16, 6, 8, true>},
    Model{"mis-galerkin-tilted-contact-balanced-16-6-8",
          ^^TiltedSize<16, 6, 8, false>},
    Model{"mis-galerkin-tilted-contact-16-8-6", ^^TiltedSize<16, 8, 6, true>},
    Model{"mis-galerkin-tilted-contact-balanced-16-8-6",
          ^^TiltedSize<16, 8, 6, false>},
    Model{"mis-galerkin-tilted-contact-16-8-8", ^^TiltedSize<16, 8, 8, true>},
    Model{"mis-galerkin-tilted-contact-balanced-16-8-8",
          ^^TiltedSize<16, 8, 8, false>},
    Model{"mis-galerkin-tilted-contact-16-10-8", ^^TiltedSize<16, 10, 8, true>},
    Model{"mis-galerkin-tilted-contact-balanced-16-10-8",
          ^^TiltedSize<16, 10, 8, false>},
    Model{"mis-galerkin-tilted-contact-20-8-8", ^^TiltedSize<20, 8, 8, true>},
    Model{"mis-galerkin-tilted-contact-balanced-20-8-8",
          ^^TiltedSize<20, 8, 8, false>},
    Model{"mis-galerkin-tilted-contact-24-12-12",
          ^^TiltedSize<24, 12, 12, true>},
    Model{"mis-galerkin-tilted-contact-balanced-24-12-12",
          ^^TiltedSize<24, 12, 12, false>},
};

// The type of a model; an unknown name does not compile.
consteval std::meta::info find(std::string_view name) {
  for (const auto &model : all)
    if (model.name == name)
      return model.type;
  for (const auto &model : galerkin_sizes)
    if (model.name == name)
      return model.type;
  for (const auto &model : tilted_sizes)
    if (model.name == name)
      return model.type;
  throw "unknown model";
}

} // namespace autowhirl::models
