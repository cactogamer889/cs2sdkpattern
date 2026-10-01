// cnetmsg_spawngroup_manifestupdate.h  ·  CS2 build 14188  ·  cs2-sdk.com
// Spawn-group manifest update. Sends incremental manifest bytes and handle.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CNETMsg_SpawnGroup_ManifestUpdate {

// instance:  server sends during streaming

// --- fields ---
inline constexpr std::ptrdiff_t spawngroupmanifest = 0x18  ; // string_t* — has-bit 0 — bytes
inline constexpr std::ptrdiff_t spawngrouphandle   = 0x20  ; // uint32 — has-bit 1
inline constexpr std::ptrdiff_t manifestincomplete = 0x24  ; // bool — has-bit 2
} // namespace CNETMsg_SpawnGroup_ManifestUpdate
