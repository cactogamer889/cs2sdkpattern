// csgousercmdpb.h  ·  CS2 build 14194  ·  cs2-sdk.com
// The top-level CS2 protobuf user command. Contains an input_history repeated field (CSGOInputHistoryEntryPB), a pointer to CBaseUserCmdPB (base), left_hand_desired, attack history indices, and prediction flags. sizeof = 0x48. This is the canonical protobuf user command in CS2's vectorized subtick pipeline.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CSGOUserCmdPB {

inline constexpr std::size_t kSize = 0x48;

// instance:  embedded in CUserCmd at +0x70 via the protobuf path

// --- fields ---
inline constexpr std::ptrdiff_t input_history               = 0x18  ; // RepeatedPtrField<CSGOInputHistoryEntryPB> — no has-bit — repeated message
inline constexpr std::ptrdiff_t base                        = 0x30  ; // CBaseUserCmdPB* — has-bit 0 — message pointer
inline constexpr std::ptrdiff_t left_hand_desired           = 0x38  ; // bool — has-bit 1
inline constexpr std::ptrdiff_t is_predicting_body_shot_fx  = 0x39  ; // bool — has-bit 2
inline constexpr std::ptrdiff_t is_predicting_head_shot_fx  = 0x3A  ; // bool — has-bit 3
inline constexpr std::ptrdiff_t is_predicting_kill_ragdolls = 0x3B  ; // bool — has-bit 4
inline constexpr std::ptrdiff_t attack1_start_history_index = 0x3C  ; // int32 — has-bit 5
inline constexpr std::ptrdiff_t attack2_start_history_index = 0x40  ; // int32 — has-bit 6
} // namespace CSGOUserCmdPB
