// cmsgvector2d.h  ·  CS2 build 14190  ·  cs2-sdk.com
// 2D vector protobuf message. Has x/y fields.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CMsgVector2D {

// instance:  embedded in protobuf messages

// --- fields ---
inline constexpr std::ptrdiff_t x = 0x18  ; // float — has-bit 0
inline constexpr std::ptrdiff_t y = 0x1C  ; // float — has-bit 1
} // namespace CMsgVector2D
