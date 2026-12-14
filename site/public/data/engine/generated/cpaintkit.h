#pragma once

// generated from cs2-sdk dump — build 14201
// A paint kit / finish inside CEconItemSchema.m_paintKits. m_name is the finish stem (e.g. fade_ak47) matched against default_generated item textures to pair finishes with items.
#include <cstddef>
#include <cstdint>

class CPaintKit {
public:
	int                          m_id                  ; // 0x0 — paint kit id
	const char*                  m_name                ; // 0x8 — finish name token
	const char*                  m_descriptionString   ; // 0x10 — legacy description string
	const char*                  m_descriptionTag      ; // 0x18 — description localization tag (used for display name)
	int                          m_rarity              ; // 0x48 — rarity for phase suffix / sort (emerald/ruby/etc.)
};
