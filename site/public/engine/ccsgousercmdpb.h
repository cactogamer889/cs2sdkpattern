// ccsgousercmdpb.h  ·  CS2 build 14178  ·  cs2-sdk.com
// The legacy protobuf-based user command (`CCSGOUserCmdPB`) still present in the input path — carries movecmds + base command. Superseded by `CSGOUserCmdPB` in the vectorized subtick pipeline but kept for older overlap.
// Reverse-engineered from client.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstdint>

namespace CCSGOUserCmdPB {

// instance:  embedded in CUserCmd (newer wrapper) at +0x70 via c_user_cmd::pb

// --- fields ---
inline constexpr std::ptrdiff_t _has_bits = 0x0   ; // uint32 — proto2 has-bits for optional fields
inline constexpr std::ptrdiff_t movecmds  = 0x8   ; // RepeatedPtrField<CMsgMove> — deferred move commands broadcast this tick
inline constexpr std::ptrdiff_t base      = 0x18  ; // CBaseUserCmdPB — base command (buttons pb + subtick steps)
} // namespace CCSGOUserCmdPB
