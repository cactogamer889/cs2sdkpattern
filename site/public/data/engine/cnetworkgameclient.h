// cnetworkgameclient.h  ·  CS2 build 14189  ·  cs2-sdk.com
// Client-side network state singleton (engine2) — connection signon state, tick bookkeeping, local player slot, background-map flag. Not a schema class.
// Reverse-engineered from engine2.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CNetworkGameClient {

// instance:  (CNetworkGameClient*)(engine2.dll + 0x90D490) — resolved by the dwNetworkGameClient signature; also reachable via NetworkSystemService
inline constexpr std::ptrdiff_t kInstance_rva = 0x91AFC0; // pattern pNetworkGameClient
inline constexpr std::ptrdiff_t kClientSidePredict_rva = 0x655E0; // pattern ClientSidePredict
inline constexpr std::ptrdiff_t kProcessTick_rva = 0x69CD0; // pattern CNetworkGameClient_ProcessTick
inline constexpr std::ptrdiff_t kSetSignonState_rva = 0x60310; // pattern Engine_NetworkGameClient_SetSignonState
// kSendMoveInternal_rva unresolved (no pattern in database)

// --- fields ---
inline constexpr std::ptrdiff_t m_pLocalPlayer     = 0xF8  ; // CPlayerSlot — local player slot index
inline constexpr std::ptrdiff_t m_bIsBackgroundMap = 0x171 ; // bool — true while in a background (community) map
inline constexpr std::ptrdiff_t m_nSignOnState     = 0x230 ; // int — CSignOnState — 0 none, 1 challenge, 2 connected, 3 new, 4 prespawn, 5 spawn, 6 full
inline constexpr std::ptrdiff_t m_nMaxClients      = 0x240 ; // int — server max player count
inline constexpr std::ptrdiff_t m_nServerTickCount = 0x24C ; // int — server-side current tick (same as deltaTick field base)
inline constexpr std::ptrdiff_t m_nDeltaTick       = 0x24C ; // int — delta/base tick for incoming snapshots
inline constexpr std::ptrdiff_t m_nClientTickCount = 0x378 ; // int — client-side predicted tick
} // namespace CNetworkGameClient
