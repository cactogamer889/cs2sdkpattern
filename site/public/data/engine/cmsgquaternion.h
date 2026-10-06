// cmsgquaternion.h  ·  CS2 build 14189  ·  cs2-sdk.com
// Quaternion protobuf message (x, y, z, w). Used in CMsgTransform.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CMsgQuaternion {

// instance:  embedded in CMsgTransform.orientation

// --- fields ---
inline constexpr std::ptrdiff_t x = 0x18  ; // float — has-bit 0
inline constexpr std::ptrdiff_t y = 0x1C  ; // float — has-bit 1
inline constexpr std::ptrdiff_t z = 0x20  ; // float — has-bit 2
inline constexpr std::ptrdiff_t w = 0x24  ; // float — has-bit 3
} // namespace CMsgQuaternion
