// cbaseusercmdpb.h  ·  CS2 build 14177  ·  cs2-sdk.com
// Base of the protobuf user command — holds the `buttons` + `viewangles` protobuf messages and the subtick-move-step repeated field (`+0x18`). APIs read/write the step list via `RepeatedPtrField<CSubtickMoveStep>`.
// Reverse-engineered from client.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstdint>

namespace CBaseUserCmdPB {

// instance:  c_user_cmd.pb.mutable_base() → +0x18 from CUserCmd

// --- fields ---
inline constexpr std::ptrdiff_t _has_bits     = 0x0   ; // uint32 — proto2 has-bits (buttons 0x1, viewangles 0x2, ...)
inline constexpr std::ptrdiff_t subtick_moves = 0x18  ; // RepeatedPtrField<CSubtickMoveStep> — k_off_subtick_moves — add/read subtick steps; pRep+tElements backed by an arena (pArena)
inline constexpr std::ptrdiff_t buttons       = 0x28  ; // CInButtonStatePB — mutable_buttons_pb() — 3x uint64 buttonstate1/2/3
inline constexpr std::ptrdiff_t viewangles    = 0x58  ; // CMsgQAngle — protobuf view angles
} // namespace CBaseUserCmdPB
