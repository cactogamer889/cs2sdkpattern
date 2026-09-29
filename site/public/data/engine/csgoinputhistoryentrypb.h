// csgoinputhistoryentrypb.h  ·  CS2 build 14186  ·  cs2-sdk.com
// One input history entry in CSGOUserCmdPB.input_history. Records the view angle, shoot position, target positions for aimbot validation, render/player tick timing, and interpolation state. sizeof = 0x78.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CSGOInputHistoryEntryPB {

inline constexpr std::size_t kSize = 0x78;

// instance:  element of CSGOUserCmdPB.input_history — arena-backed RepeatedPtrField

// --- fields ---
inline constexpr std::ptrdiff_t view_angles           = 0x18  ; // CMsgQAngle* — has-bit 0 — message
inline constexpr std::ptrdiff_t cl_interp             = 0x20  ; // CSGOInterpolationInfoPB_CL* — has-bit 1 — message
inline constexpr std::ptrdiff_t sv_interp0            = 0x28  ; // CSGOInterpolationInfoPB* — has-bit 2 — message
inline constexpr std::ptrdiff_t sv_interp1            = 0x30  ; // CSGOInterpolationInfoPB* — has-bit 3 — message
inline constexpr std::ptrdiff_t player_interp         = 0x38  ; // CSGOInterpolationInfoPB* — has-bit 4 — message
inline constexpr std::ptrdiff_t shoot_position        = 0x40  ; // CMsgVector* — has-bit 5 — message (origin for aimbot)
inline constexpr std::ptrdiff_t target_head_pos_check = 0x48  ; // CMsgVector* — has-bit 6 — message (head pos check)
inline constexpr std::ptrdiff_t target_abs_pos_check  = 0x50  ; // CMsgVector* — has-bit 7 — message (abs pos check)
inline constexpr std::ptrdiff_t target_abs_ang_check  = 0x58  ; // CMsgQAngle* — has-bit 8 — message (abs ang check)
inline constexpr std::ptrdiff_t render_tick_count     = 0x60  ; // int32 — has-bit 9
inline constexpr std::ptrdiff_t render_tick_fraction  = 0x64  ; // float — has-bit 10
inline constexpr std::ptrdiff_t player_tick_count     = 0x68  ; // int32 — has-bit 11
inline constexpr std::ptrdiff_t player_tick_fraction  = 0x6C  ; // float — has-bit 12
inline constexpr std::ptrdiff_t frame_number          = 0x70  ; // int32 — has-bit 13
inline constexpr std::ptrdiff_t target_ent_index      = 0x74  ; // int32 — has-bit 14
} // namespace CSGOInputHistoryEntryPB
