// cmsgrgba.h  ·  CS2 build 14194  ·  cs2-sdk.com
// RGBA color protobuf message (4× int32). Used in CNETMsg_DebugOverlay.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CMsgRGBA {

// instance:  embedded in CNETMsg_DebugOverlay.colors

// --- fields ---
inline constexpr std::ptrdiff_t r = 0x18  ; // int32 — has-bit 0
inline constexpr std::ptrdiff_t g = 0x1C  ; // int32 — has-bit 1
inline constexpr std::ptrdiff_t b = 0x20  ; // int32 — has-bit 2
inline constexpr std::ptrdiff_t a = 0x24  ; // int32 — has-bit 3
} // namespace CMsgRGBA
