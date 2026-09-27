// cconvar.h  ·  CS2 build 14185  ·  cs2-sdk.com
// A registered console variable (tier0). Header of the CUtlTSHash<CConVar> registry; value union at +0x58 holds the current typed value (float / int / bool / string pointer).
// Reverse-engineered from tier0.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CConVar {

// instance:  (ICvar*)(tier0.dll + 0x3A44F0) — the VEngineCvar007 interface object; Find() walks registry entries
inline constexpr std::ptrdiff_t kInstance_rva = 0x3A9568; // pattern pCvarRegistry
// kFind_rva unresolved (no pattern in database)

// --- fields ---
inline constexpr std::ptrdiff_t szName          = 0x0   ; // const char* — convar name
inline constexpr std::ptrdiff_t m_pDefaultValue = 0x8   ; // CVValue_t* — default value pointer
inline constexpr std::ptrdiff_t szDescription   = 0x20  ; // const char* — description string
inline constexpr std::ptrdiff_t nType           = 0x28  ; // EConVarType — EConVarType enum (short)
inline constexpr std::ptrdiff_t nRegistered     = 0x2C  ; // uint32 — registration sequence
inline constexpr std::ptrdiff_t nFlags          = 0x30  ; // uint32 — FCVAR_* flags (FCVAR_HIDDEN bit 4, FCVAR_CHEAT bit 14)
inline constexpr std::ptrdiff_t value           = 0x58  ; // CVValue_t — current value union — read float at 0x58 for numeric convars
} // namespace CConVar
