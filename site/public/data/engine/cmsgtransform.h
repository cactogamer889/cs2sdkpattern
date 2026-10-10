// cmsgtransform.h  ·  CS2 build 14190  ·  cs2-sdk.com
// Position + orientation + scale transform protobuf message.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CMsgTransform {

// instance:  embedded in spawn group load messages

// --- fields ---
inline constexpr std::ptrdiff_t position    = 0x18  ; // CMsgVector* — has-bit 0
inline constexpr std::ptrdiff_t orientation = 0x20  ; // CMsgQuaternion* — has-bit 1
inline constexpr std::ptrdiff_t scale       = 0x28  ; // float — has-bit 2
} // namespace CMsgTransform
