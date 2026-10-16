// csgointerpolationinfopb.h  ·  CS2 build 14191  ·  cs2-sdk.com
// Server-side interpolation info. Carries source/destination ticks and interpolation fraction.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CSGOInterpolationInfoPB {

inline constexpr std::size_t kSize = 0x28;

// instance:  embedded in CSGOInputHistoryEntryPB.sv_interp0/1, player_interp

// --- fields ---
inline constexpr std::ptrdiff_t frac     = 0x18  ; // float — has-bit 0
inline constexpr std::ptrdiff_t src_tick = 0x1C  ; // int32 — has-bit 1
inline constexpr std::ptrdiff_t dst_tick = 0x20  ; // int32 — has-bit 2
} // namespace CSGOInterpolationInfoPB
