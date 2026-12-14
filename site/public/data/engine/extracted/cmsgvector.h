// cmsgvector.h  ·  CS2 build 14201  ·  cs2-sdk.com
// Generic 3D vector protobuf message. Base type used by shoot positions, world offsets, and many CS2 network messages. has-bit i: *(uint32_t*)((char*)msg + 0x10) & (1u << i)
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CMsgVector {

inline constexpr std::size_t kSize = 0x28;

// instance:  embedded in many network messages

// --- fields ---
inline constexpr std::ptrdiff_t x = 0x18  ; // float — has-bit 0
inline constexpr std::ptrdiff_t y = 0x1C  ; // float — has-bit 1
inline constexpr std::ptrdiff_t z = 0x20  ; // float — has-bit 2
inline constexpr std::ptrdiff_t w = 0x24  ; // float — has-bit 3
} // namespace CMsgVector
