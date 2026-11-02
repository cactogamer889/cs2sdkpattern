// csvcmsg_gameevent_key_t.h  ·  CS2 build 14194  ·  cs2-sdk.com
// Key/value pair inside CSVCMsg_GameEvent.keys. Tagged union: type field selects which val_* is active.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CSVCMsg_GameEvent_key_t {

// instance:  element of CSVCMsg_GameEvent.keys

// --- fields ---
inline constexpr std::ptrdiff_t type       = 0x38  ; // int32 — has-bit 0 — value type tag
inline constexpr std::ptrdiff_t val_string = 0x40  ; // string_t* — has-bit 1 — string
inline constexpr std::ptrdiff_t val_float  = 0x18  ; // float — no has-bit — float value
inline constexpr std::ptrdiff_t val_long   = 0x0   ; // int32 — has-bit 16 — int32 value (union start)
inline constexpr std::ptrdiff_t val_short  = 0x1   ; // int32 — has-bit 8 — short value
inline constexpr std::ptrdiff_t val_bool   = 0x10  ; // bool — no has-bit
inline constexpr std::ptrdiff_t val_uint64 = 0x8   ; // uint64 — no has-bit
} // namespace CSVCMsg_GameEvent_key_t
