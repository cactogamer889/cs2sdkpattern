// cpaintkit.h  ·  CS2 build 14189  ·  cs2-sdk.com
// A paint kit / finish inside CEconItemSchema.m_paintKits. m_name is the finish stem (e.g. fade_ak47) matched against default_generated item textures to pair finishes with items.
// Reverse-engineered from client.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CPaintKit {

// instance:  node value in CEconItemSchema.m_paintKits

// --- fields ---
inline constexpr std::ptrdiff_t m_id                = 0x0   ; // int — paint kit id
inline constexpr std::ptrdiff_t m_name              = 0x8   ; // const char* — finish name token
inline constexpr std::ptrdiff_t m_descriptionString = 0x10  ; // const char* — legacy description string
inline constexpr std::ptrdiff_t m_descriptionTag    = 0x18  ; // const char* — description localization tag (used for display name)
inline constexpr std::ptrdiff_t m_rarity            = 0x48  ; // int — rarity for phase suffix / sort (emerald/ruby/etc.)
} // namespace CPaintKit
