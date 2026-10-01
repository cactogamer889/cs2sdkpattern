// cinbuttonstatepb.h  ·  CS2 build 14188  ·  cs2-sdk.com
// Protobuf mirror of the native button state inside CBaseUserCmdPB. Three 64-bit masks: buttonstate1 (down), buttonstate2 (queued-down), buttonstate3 (queued-change). Kept in sync by the subtick recorder.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CInButtonStatePB {

inline constexpr std::size_t kSize = 0x30;

// instance:  CBaseUserCmdPB.buttons_pb (+0x38) — POINTER to heap CInButtonStatePB (alloc 0x30), NOT inline

// --- fields ---
inline constexpr std::ptrdiff_t buttonstate1 = 0x18  ; // uint64 — has-bit 0 — currently down mask
inline constexpr std::ptrdiff_t buttonstate2 = 0x20  ; // uint64 — has-bit 1 — queued-down mask
inline constexpr std::ptrdiff_t buttonstate3 = 0x28  ; // uint64 — has-bit 2 — queued-change mask
} // namespace CInButtonStatePB
