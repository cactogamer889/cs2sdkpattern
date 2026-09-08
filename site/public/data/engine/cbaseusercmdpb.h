// cbaseusercmdpb.h  ·  CS2 build 14180  ·  cs2-sdk.com
// Base protobuf user command — carries the subtick move-step list, buttons protobuf, viewangles, and all input scalars (forwardmove, leftmove, upmove, impulse, weaponselect, mousedx/dy). The central struct in CS2's input pipeline. sizeof = 0x88.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstdint>

namespace CBaseUserCmdPB {

// instance:  CUserCmdBasePB.base (+0x18), CSGOUserCmdPB.base (+0x30)

// --- fields ---
inline constexpr std::ptrdiff_t subtick_moves                 = 0x18  ; // RepeatedPtrField<CSubtickMoveStep> — no has-bit — repeated message
inline constexpr std::ptrdiff_t move_crc                      = 0x30  ; // string_t* — has-bit 0 — bytes
inline constexpr std::ptrdiff_t viewangles                    = 0x38  ; // CMsgQAngle* — has-bit 1 — message
inline constexpr std::ptrdiff_t forwardmove                   = 0x40  ; // float — has-bit 2
inline constexpr std::ptrdiff_t execution_notes               = 0x48  ; // CBaseUserCmdExecutionNotes* — has-bit 3 — message
inline constexpr std::ptrdiff_t legacy_command_number         = 0x50  ; // int32 — has-bit 4
inline constexpr std::ptrdiff_t client_tick                   = 0x54  ; // int32 — has-bit 5
inline constexpr std::ptrdiff_t leftmove                      = 0x58  ; // float — has-bit 6
inline constexpr std::ptrdiff_t upmove                        = 0x5C  ; // float — has-bit 7
inline constexpr std::ptrdiff_t impulse                       = 0x60  ; // int32 — has-bit 8
inline constexpr std::ptrdiff_t weaponselect                  = 0x64  ; // int32 — has-bit 9
inline constexpr std::ptrdiff_t random_seed                   = 0x68  ; // int32 — has-bit 10
inline constexpr std::ptrdiff_t mousedx                       = 0x6C  ; // int32 — has-bit 11
inline constexpr std::ptrdiff_t mousedy                       = 0x70  ; // int32 — has-bit 12
inline constexpr std::ptrdiff_t pawn_entity_handle            = 0x74  ; // uint32 — has-bit 13
inline constexpr std::ptrdiff_t buttons_pb                    = 0x78  ; // CInButtonStatePB — has-bit 14 — inline embedded (0x4 byte base, actual 0x30 struct)
inline constexpr std::ptrdiff_t consumed_server_angle_changes = 0x7C  ; // uint32 — has-bit 15
inline constexpr std::ptrdiff_t cmd_flags                     = 0x80  ; // int32 — has-bit 16
inline constexpr std::ptrdiff_t prediction_offset_ticks_x256  = 0x84  ; // uint32 — has-bit 17
} // namespace CBaseUserCmdPB
