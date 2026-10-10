// cmsg_cvars.h  ·  CS2 build 14190  ·  cs2-sdk.com
// Container of console-variable key/value pairs. Carried by CNETMsg_SetConVar.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CMsg_CVars {

// instance:  CNETMsg_SetConVar.convars → +0x18

// --- fields ---
inline constexpr std::ptrdiff_t cvars = 0x18  ; // RepeatedPtrField<CMsg_CVars.CVar> — has-bit 0
} // namespace CMsg_CVars
