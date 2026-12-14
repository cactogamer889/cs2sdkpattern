// csvcmsg_gamesessionconfiguration.h  ·  CS2 build 14201  ·  cs2-sdk.com
// Game session configuration from server. Carries hostname, map name, gamemode, tick interval, player limits, and flags (multiplayer, headless, background, transition).
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CSVCMsg_GameSessionConfiguration {

// instance:  server sends during connection setup

// --- fields ---
inline constexpr std::ptrdiff_t hostname          = 0x18  ; // string_t* — has-bit 0 — string
inline constexpr std::ptrdiff_t savegamename      = 0x20  ; // string_t* — has-bit 1 — string
inline constexpr std::ptrdiff_t s1_mapname        = 0x28  ; // string_t* — has-bit 2 — string
inline constexpr std::ptrdiff_t gamemode          = 0x30  ; // string_t* — has-bit 3 — string
inline constexpr std::ptrdiff_t server_ip_address = 0x38  ; // string_t* — has-bit 4 — string
inline constexpr std::ptrdiff_t data              = 0x40  ; // string_t* — has-bit 5 — bytes
inline constexpr std::ptrdiff_t landmarkname      = 0x48  ; // string_t* — has-bit 6 — string
inline constexpr std::ptrdiff_t no_steam_server   = 0x50  ; // bool — has-bit 7
inline constexpr std::ptrdiff_t is_multiplayer    = 0x58  ; // bool — has-bit 8
inline constexpr std::ptrdiff_t is_loadsavegame   = 0x59  ; // bool — has-bit 9
inline constexpr std::ptrdiff_t is_background_map = 0x5A  ; // bool — has-bit 10
inline constexpr std::ptrdiff_t is_headless       = 0x5B  ; // bool — has-bit 11
inline constexpr std::ptrdiff_t min_client_limit  = 0x5C  ; // uint32 — has-bit 12
inline constexpr std::ptrdiff_t max_client_limit  = 0x60  ; // uint32 — has-bit 13
inline constexpr std::ptrdiff_t max_clients       = 0x64  ; // uint32 — has-bit 14
inline constexpr std::ptrdiff_t tick_interval     = 0x68  ; // uint32 — has-bit 15 — fixed32
inline constexpr std::ptrdiff_t is_localonly      = 0x6C  ; // bool — has-bit 16
inline constexpr std::ptrdiff_t is_transition     = 0x6D  ; // bool — has-bit 17
inline constexpr std::ptrdiff_t previouslevel     = 0x6E  ; // string_t* — has-bit 18 — string
} // namespace CSVCMsg_GameSessionConfiguration
