// cmsgqangle.h  ·  CS2 build 14202  ·  cs2-sdk.com
// Quaternion angle (pitch/yaw/roll) protobuf message. Primary view-angle transport in CBaseUserCmdPB and CSGOInputHistoryEntryPB.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CMsgQAngle {

inline constexpr std::size_t kSize = 0x28;

// instance:  embedded in CBaseUserCmdPB.viewangles, CSGOInputHistoryEntryPB.view_angles

// --- fields ---
inline constexpr std::ptrdiff_t x = 0x18  ; // float — has-bit 0 — pitch
inline constexpr std::ptrdiff_t y = 0x1C  ; // float — has-bit 1 — yaw
inline constexpr std::ptrdiff_t z = 0x20  ; // float — has-bit 2 — roll
} // namespace CMsgQAngle
