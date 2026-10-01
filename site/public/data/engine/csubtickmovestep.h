// csubtickmovestep.h  ·  CS2 build 14188  ·  cs2-sdk.com
// One subtick move step in CBaseUserCmdPB.subtick_moves (arena-backed RepeatedPtrField). Records a single button-edge + fractional server time + optional analog/view deltas so the server can re-simulate precisely.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CSubtickMoveStep {

inline constexpr std::size_t kSize = 0x38;

// instance:  element of CBaseUserCmdPB.subtick_moves (+0x18) — sizeof 0x38

// --- fields ---
inline constexpr std::ptrdiff_t button               = 0x18  ; // uint64 — has-bit 0 — button whose edge
inline constexpr std::ptrdiff_t pressed              = 0x20  ; // bool — has-bit 1 — true=press, false=release
inline constexpr std::ptrdiff_t when                 = 0x24  ; // float — has-bit 2 — fractional server time
inline constexpr std::ptrdiff_t analog_forward_delta = 0x28  ; // float — has-bit 3 — analog forward delta
inline constexpr std::ptrdiff_t analog_left_delta    = 0x2C  ; // float — has-bit 4 — analog left delta
inline constexpr std::ptrdiff_t pitch_delta          = 0x30  ; // float — has-bit 5
inline constexpr std::ptrdiff_t yaw_delta            = 0x34  ; // float — has-bit 6
} // namespace CSubtickMoveStep
