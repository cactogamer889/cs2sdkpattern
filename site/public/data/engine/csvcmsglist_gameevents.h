// csvcmsglist_gameevents.h  ·  CS2 build 14202  ·  cs2-sdk.com
// Batch of game events with per-event tick stamps.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CSVCMsgList_GameEvents {

// instance:  used in snapshot batching

// --- fields ---
inline constexpr std::ptrdiff_t events = 0x20  ; // RepeatedPtrField<CSVCMsgList_GameEvents.event_t> — has-bit 1 — repeated message
} // namespace CSVCMsgList_GameEvents
