// cnetmsg_stringcmd.h  ·  CS2 build 14191  ·  cs2-sdk.com
// Raw console command string sent from client to server. Carries the command text and an optional prediction sync value.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CNETMsg_StringCmd {

// instance:  client sends when executing +forward, say, etc.

// --- fields ---
inline constexpr std::ptrdiff_t command         = 0x18  ; // string_t* — has-bit 0 — string
inline constexpr std::ptrdiff_t prediction_sync = 0x20  ; // uint32 — has-bit 1
} // namespace CNETMsg_StringCmd
