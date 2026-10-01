// cmsg_cvars_cvar.h  ·  CS2 build 14188  ·  cs2-sdk.com
// Single console variable name/value pair inside CMsg_CVars.cvars. No has-bits (proto3 sub-message).
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CMsg_CVars_CVar {

// instance:  element of CMsg_CVars.cvars

// --- fields ---
inline constexpr std::ptrdiff_t name = 0x10  ; // string_t* — string — no has-bit
} // namespace CMsg_CVars_CVar
