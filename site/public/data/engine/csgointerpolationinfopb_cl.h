// csgointerpolationinfopb_cl.h  ·  CS2 build 14201  ·  cs2-sdk.com
// Client-side interpolation info. Carries only the interpolation fraction (no tick pair — client derives ticks from render state).
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CSGOInterpolationInfoPB_CL {

// instance:  embedded in CSGOInputHistoryEntryPB.cl_interp

// --- fields ---
inline constexpr std::ptrdiff_t frac = 0x18  ; // float — has-bit 0
} // namespace CSGOInterpolationInfoPB_CL
