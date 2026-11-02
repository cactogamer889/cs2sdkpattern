// cinbuttonstate.h  ·  CS2 build 14194  ·  cs2-sdk.com
// Triple-mask button state used by CUserCmd (m_button_state). Three 64-bit masks encode down / queued-down / queued-change so subtick macros know press vs hold vs release.
// Reverse-engineered from client.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CInButtonState {

inline constexpr std::size_t kSize = 0x20;

// instance:  embedded in CUserCmd at +0x70 (after the CSGOUserCmdPB) and in CCSPlayer_MovementServices.m_nButtons

// --- fields ---
inline constexpr std::ptrdiff_t vtable          = 0x0   ; // void** — CInButtonState vftable
inline constexpr std::ptrdiff_t m_button_state  = 0x8   ; // uint64 — currently down mask (IN_ATTACK=1, IN_JUMP=2, IN_DUCK=4, ...)
inline constexpr std::ptrdiff_t m_button_state2 = 0x10  ; // uint64 — queued-down mask (pressed this command)
inline constexpr std::ptrdiff_t m_button_state3 = 0x18  ; // uint64 — queued-change mask (edge transitions, subtick gate)
} // namespace CInButtonState
