// cnetmsg_spawngroup_unload.h  ·  CS2 build 14191  ·  cs2-sdk.com
// Spawn-group unload notification.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CNETMsg_SpawnGroup_Unload {

// instance:  server sends on group unload

// --- fields ---
inline constexpr std::ptrdiff_t spawngrouphandle = 0x18  ; // uint32 — has-bit 0
inline constexpr std::ptrdiff_t flags            = 0x1C  ; // uint32 — has-bit 1
inline constexpr std::ptrdiff_t tickcount        = 0x20  ; // int32 — has-bit 2
} // namespace CNETMsg_SpawnGroup_Unload
