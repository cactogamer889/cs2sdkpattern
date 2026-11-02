// cnetmsg_signonstate.h  ·  CS2 build 14194  ·  cs2-sdk.com
// Signon/connection state notification from server. Tracks which of the 7 SignonState_t phases the client is in, plus map name, player count, and addons.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CNETMsg_SignonState {

// instance:  server sends on connection state changes

// --- fields ---
inline constexpr std::ptrdiff_t players_networkids = 0x18  ; // RepeatedPtrField<string_t> — repeated string — no has-bit
inline constexpr std::ptrdiff_t map_name           = 0x30  ; // string_t* — has-bit 0 — string
inline constexpr std::ptrdiff_t addons             = 0x38  ; // string_t* — has-bit 1 — string
inline constexpr std::ptrdiff_t signon_state       = 0x40  ; // int32 — has-bit 2 — enum SignonState_t (0=NONE..6=FULL)
inline constexpr std::ptrdiff_t spawn_count        = 0x44  ; // uint32 — has-bit 3
inline constexpr std::ptrdiff_t num_server_players = 0x48  ; // uint32 — has-bit 4
} // namespace CNETMsg_SignonState
