// cinbuttonstatepb.h  ·  CS2 build 14178  ·  cs2-sdk.com
// Protobuf mirror of the native button state inside CBaseUserCmdPB. Kept in sync by the subtick recorder so server replication matches the native mask.
// Reverse-engineered from client.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstdint>

namespace CInButtonStatePB {

// instance:  CBaseUserCmdPB.mutable_buttons_pb()

// --- fields ---
inline constexpr std::ptrdiff_t _has_bits    = 0x0   ; // uint32 — has-bits
inline constexpr std::ptrdiff_t buttonstate1 = 0x8   ; // uint64 — down mask
inline constexpr std::ptrdiff_t buttonstate2 = 0x10  ; // uint64 — queued-down mask
inline constexpr std::ptrdiff_t buttonstate3 = 0x18  ; // uint64 — queued-change mask
} // namespace CInButtonStatePB
