// cnetmsg_tick.h  ·  CS2 build 14194  ·  cs2-sdk.com
// Server tick synchronization message. The most frequent network message — carries tick number, host timing stats, and HLTV replay state.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CNETMsg_Tick {

// instance:  received every server tick

// --- fields ---
inline constexpr std::ptrdiff_t tick                                 = 0x18  ; // uint32 — has-bit 1 — server tick
inline constexpr std::ptrdiff_t host_computationtime                 = 0x20  ; // uint32 — has-bit 2
inline constexpr std::ptrdiff_t host_computationtime_std_deviation   = 0x24  ; // uint32 — has-bit 3
inline constexpr std::ptrdiff_t legacy_host_loss                     = 0x28  ; // uint32 — has-bit 4
inline constexpr std::ptrdiff_t host_unfiltered_frametime            = 0x2C  ; // uint32 — has-bit 5
inline constexpr std::ptrdiff_t hltv_replay_flags                    = 0x30  ; // uint32 — has-bit 6
inline constexpr std::ptrdiff_t expected_long_tick                   = 0x34  ; // uint32 — has-bit 7
inline constexpr std::ptrdiff_t expected_long_tick_reason            = 0x18  ; // string_t* — has-bit 0 — string
inline constexpr std::ptrdiff_t host_frame_dropped_pct_x10           = 0x38  ; // uint32 — has-bit 8
inline constexpr std::ptrdiff_t host_frame_irregular_arrival_pct_x10 = 0x3C  ; // uint32 — has-bit 9
} // namespace CNETMsg_Tick
