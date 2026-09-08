// csubtickmovestep.h  ·  CS2 build 14178  ·  cs2-sdk.com
// One subtick move step placed in `CBaseUserCmdPB.subtick_moves` (arena-backed RepeatedPtrField). Each records a single button-edge + the fractional server time it occurred so the server can re-simulate precisely.
// Reverse-engineered from client.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstdint>

namespace CSubtickMoveStep {

// instance:  element of CBaseUserCmdPB.subtick_moves (+0x18) — tElements owns instances created via maintsys CreateSubtickMoveStep/schema

// --- fields ---
inline constexpr std::ptrdiff_t m_button  = 0x0   ; // uint64 — button whose edge this step records
inline constexpr std::ptrdiff_t m_pressed = 0x8   ; // bool — true = press, false = release
inline constexpr std::ptrdiff_t m_when    = 0x10  ; // float — fractional server time of the edge
} // namespace CSubtickMoveStep
