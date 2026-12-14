#pragma once

// generated from cs2-sdk dump — build 14201
// Static definition of all economy items: the sorted item-definition map (every weapon/knife/glove/agent) and the paint-kit map used to enumerate finishes without a live entity. Offsets from the blegacyatt SDK.
#include <cstddef>
#include <cstdint>

class CEconItemSchema {
public:
	CUtlMap<defidx,CEconItemDefinition*> m_sortItemDefMap      ; // 0xF8 — get_sorted_item_definition_map() — all item definitions
	CUtlMap<int,CPaintKit*>      m_paintKits           ; // 0x2F0 — get_paint_kits() — every paint kit / finish
	CUtlMap<int,CMusicKit*>      m_musicKits           ; // 0x4D0 — get_music_kits()
};
