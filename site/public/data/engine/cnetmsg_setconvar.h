// cnetmsg_setconvar.h  ·  CS2 build 14202  ·  cs2-sdk.com
// Console-variable replication message. Wraps a CMsg_CVars carrying all convar changes.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CNETMsg_SetConVar {

// instance:  carries CMsg_CVars

// --- fields ---
inline constexpr std::ptrdiff_t convars = 0x18  ; // CMsg_CVars* — has-bit 0 — message
} // namespace CNETMsg_SetConVar
