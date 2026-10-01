// cnetmsg_debugoverlay.h  ·  CS2 build 14188  ·  cs2-sdk.com
// Debug overlay message carrying vectors, colors, dimensions, times, bools, uint64s, and strings for server-side debug drawing.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CNETMsg_DebugOverlay {

// instance:  server sends for debug rendering

// --- fields ---
inline constexpr std::ptrdiff_t vectors    = 0x18  ; // RepeatedPtrField<CMsgVector> — repeated message — no has-bit
inline constexpr std::ptrdiff_t colors     = 0x30  ; // RepeatedPtrField<CMsgRGBA> — repeated message — no has-bit
inline constexpr std::ptrdiff_t dimensions = 0x48  ; // RepeatedField<float> — repeated float — no has-bit
inline constexpr std::ptrdiff_t times      = 0x60  ; // RepeatedField<float> — repeated float — no has-bit
inline constexpr std::ptrdiff_t bools      = 0x78  ; // RepeatedField<bool> — repeated bool — no has-bit
inline constexpr std::ptrdiff_t uint64s    = 0x90  ; // RepeatedField<uint64> — repeated uint64 — no has-bit
inline constexpr std::ptrdiff_t strings    = 0xA8  ; // RepeatedPtrField<string_t> — repeated string — no has-bit
inline constexpr std::ptrdiff_t etype      = 0xC0  ; // int32 — has-bit 0
} // namespace CNETMsg_DebugOverlay
