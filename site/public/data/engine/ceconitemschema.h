// ceconitemschema.h  ·  CS2 build 14191  ·  cs2-sdk.com
// Static definition of all economy items: the sorted item-definition map (every weapon/knife/glove/agent) and the paint-kit map used to enumerate finishes without a live entity. Offsets from the blegacyatt SDK.
// Reverse-engineered from client.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CEconItemSchema {

// instance:  CEconItemSystem::GetEconItemSchema() return; maps are CUtlMap red-black trees

// --- fields ---
inline constexpr std::ptrdiff_t m_sortItemDefMap = 0xF8  ; // CUtlMap<defidx,CEconItemDefinition*> — get_sorted_item_definition_map() — all item definitions
inline constexpr std::ptrdiff_t m_paintKits      = 0x2F0 ; // CUtlMap<int,CPaintKit*> — get_paint_kits() — every paint kit / finish
inline constexpr std::ptrdiff_t m_musicKits      = 0x4D0 ; // CUtlMap<int,CMusicKit*> — get_music_kits()
} // namespace CEconItemSchema
