// csvcmsg_gameevent.h  ·  CS2 build 14191  ·  cs2-sdk.com
// Single game event from server. Carries eventid, event_name, and a repeated list of key/value pairs.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CSVCMsg_GameEvent {

// instance:  server sends for game events (player_death, round_start, ...)

// --- fields ---
inline constexpr std::ptrdiff_t eventid    = 0x18  ; // int32 — has-bit 0
inline constexpr std::ptrdiff_t event_name = 0x20  ; // string_t* — has-bit 1 — string
inline constexpr std::ptrdiff_t keys       = 0x28  ; // RepeatedPtrField<CSVCMsg_GameEvent_key_t> — has-bit 2 — repeated message
} // namespace CSVCMsg_GameEvent
