// ceconitemsystem.h  ·  CS2 build 14202  ·  cs2-sdk.com
// Economy item system singleton. Reached from CCSource2Client the same way skinchangers do; obscures the global item definition & paint-kit schemas.
// Reverse-engineered from client.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CEconItemSystem {

// instance:  CCSource2Client::GetEconItemSystem() — vtable slot 128 in the blegacyatt SDK
// kGetEconItemSchema_rva unresolved (no pattern in database)

// --- fields ---
inline constexpr std::ptrdiff_t m_ptrItemSchema = 0x8   ; // CEconItemSchema* — GetEconItemSchema(): reads the schema pointer at +0x8
} // namespace CEconItemSystem
