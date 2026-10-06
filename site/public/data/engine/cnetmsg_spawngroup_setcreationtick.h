// cnetmsg_spawngroup_setcreationtick.h  ·  CS2 build 14189  ·  cs2-sdk.com
// Spawn-group creation tick assignment.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CNETMsg_SpawnGroup_SetCreationTick {

// instance:  server sends after load

// --- fields ---
inline constexpr std::ptrdiff_t spawngrouphandle = 0x18  ; // uint32 — has-bit 0
inline constexpr std::ptrdiff_t tickcount        = 0x1C  ; // int32 — has-bit 1
inline constexpr std::ptrdiff_t creationsequence = 0x20  ; // uint32 — has-bit 2
} // namespace CNETMsg_SpawnGroup_SetCreationTick
