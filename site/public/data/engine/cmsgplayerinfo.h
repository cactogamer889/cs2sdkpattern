// cmsgplayerinfo.h  ·  CS2 build 14201  ·  cs2-sdk.com
// Player identity protobuf message. Carries name, xuid, steamid, userid, fakeplayer, ishltv.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CMsgPlayerInfo {

// instance:  embedded in CSVCMsg_CmdKeyValues / game event lists

// --- fields ---
inline constexpr std::ptrdiff_t name       = 0x18  ; // string_t* — has-bit 0 — string
inline constexpr std::ptrdiff_t xuid       = 0x20  ; // uint64 — has-bit 1 — fixed64
inline constexpr std::ptrdiff_t steamid    = 0x28  ; // uint64 — has-bit 2 — fixed64
inline constexpr std::ptrdiff_t userid     = 0x30  ; // int32 — has-bit 3 — int32
inline constexpr std::ptrdiff_t fakeplayer = 0x34  ; // bool — has-bit 4 — bool
inline constexpr std::ptrdiff_t ishltv     = 0x35  ; // bool — has-bit 5 — bool
} // namespace CMsgPlayerInfo
