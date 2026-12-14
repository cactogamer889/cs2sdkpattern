#pragma once

// generated from cs2-sdk dump — build 14201
// One item definition from CEconItemSchema's sorted map. `item_type` is a localized hashable string (#CSGO_Type_Knife / #Type_Hands / #Type_CustomPlayer) that drives knife/glove/agent classification; get_model_name() feeds the item-schema walker.
#include <cstddef>
#include <cstdint>

class CEconItemDefinition {
public:
	void*                        m_pKvItem             ; // 0x8 — keyvalues item block
	uint16                       m_iDefinitionIndex    ; // 0x10 — definition index — >=500 knife range (CSGO_Type_Knife), 5028/5029 default gloves
	uint8                        m_iItemRarity         ; // 0x37 — item rarity (0=default, 5=gold ...)
	char*                        m_szItemBaseName      ; // 0xA0 — localized base-name token
	char*                        m_szItemType          ; // 0xB0 — item type token (#CSGO_Type_Knife, #Type_Hands, #Type_CustomPlayer, weapon classes)
	char*                        m_szItemDesc          ; // 0xC0 — item description
	const char*                  m_pModelName          ; // 0x148 — get_model_name() — model path used for T/CT agent + knife/glove classification
	const char*                  m_pSimpleWeaponName   ; // 0x230 — get_simple_weapon_name() — e.g. weapon_ak47
	const char*                  m_pWeaponName         ; // 0x248 — get_weapon_name()
	const char*                  m_pItemName           ; // 0x260 — get_item_name() — stem used to match paint kits via default_generated/<stem>_<kit>_light_png.vtex_c
	const char*                  m_pViewModel          ; // 0x348 — get_view_model()
};
