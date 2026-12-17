// ceconitemdefinition.h  ·  CS2 build 14202  ·  cs2-sdk.com
// One item definition from CEconItemSchema's sorted map. `item_type` is a localized hashable string (#CSGO_Type_Knife / #Type_Hands / #Type_CustomPlayer) that drives knife/glove/agent classification; get_model_name() feeds the item-schema walker.
// Reverse-engineered from client.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CEconItemDefinition {

// instance:  node value in CEconItemSchema.m_sortItemDefMap

// --- fields ---
inline constexpr std::ptrdiff_t m_pKvItem           = 0x8   ; // void* — keyvalues item block
inline constexpr std::ptrdiff_t m_iDefinitionIndex  = 0x10  ; // uint16 — definition index — >=500 knife range (CSGO_Type_Knife), 5028/5029 default gloves
inline constexpr std::ptrdiff_t m_iItemRarity       = 0x37  ; // uint8 — item rarity (0=default, 5=gold ...)
inline constexpr std::ptrdiff_t m_szItemBaseName    = 0xA0  ; // char* — localized base-name token
inline constexpr std::ptrdiff_t m_szItemType        = 0xB0  ; // char* — item type token (#CSGO_Type_Knife, #Type_Hands, #Type_CustomPlayer, weapon classes)
inline constexpr std::ptrdiff_t m_szItemDesc        = 0xC0  ; // char* — item description
inline constexpr std::ptrdiff_t m_pModelName        = 0x148 ; // const char* — get_model_name() — model path used for T/CT agent + knife/glove classification
inline constexpr std::ptrdiff_t m_pSimpleWeaponName = 0x230 ; // const char* — get_simple_weapon_name() — e.g. weapon_ak47
inline constexpr std::ptrdiff_t m_pWeaponName       = 0x248 ; // const char* — get_weapon_name()
inline constexpr std::ptrdiff_t m_pItemName         = 0x260 ; // const char* — get_item_name() — stem used to match paint kits via default_generated/<stem>_<kit>_light_png.vtex_c
inline constexpr std::ptrdiff_t m_pViewModel        = 0x348 ; // const char* — get_view_model()
} // namespace CEconItemDefinition
