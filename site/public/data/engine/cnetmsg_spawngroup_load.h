// cnetmsg_spawngroup_load.h  ·  CS2 build 14189  ·  cs2-sdk.com
// Spawn-group load message from server. Carries world name, entity filter, manifest, and world offset transform for loading a map or map segment.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CNETMsg_SpawnGroup_Load {

// instance:  server sends during map load

// --- fields ---
inline constexpr std::ptrdiff_t worldname              = 0x18  ; // string_t* — has-bit 0 — string
inline constexpr std::ptrdiff_t entitylumpname         = 0x20  ; // string_t* — has-bit 1 — string
inline constexpr std::ptrdiff_t entityfiltername       = 0x28  ; // string_t* — has-bit 2 — string
inline constexpr std::ptrdiff_t spawngroupmanifest     = 0x30  ; // string_t* — has-bit 3 — bytes
inline constexpr std::ptrdiff_t localnamefixup         = 0x38  ; // string_t* — has-bit 4 — string
inline constexpr std::ptrdiff_t parentnamefixup        = 0x40  ; // string_t* — has-bit 5 — string
inline constexpr std::ptrdiff_t savegamefilename       = 0x48  ; // string_t* — has-bit 6 — string
inline constexpr std::ptrdiff_t worldgroupname         = 0x50  ; // string_t* — has-bit 7 — string
inline constexpr std::ptrdiff_t world_offset_pos       = 0x58  ; // CMsgVector* — has-bit 8 — message
inline constexpr std::ptrdiff_t world_offset_angle     = 0x60  ; // CMsgQAngle* — has-bit 9 — message
inline constexpr std::ptrdiff_t spawngrouphandle       = 0x68  ; // uint32 — has-bit 10
inline constexpr std::ptrdiff_t spawngroupownerhandle  = 0x6C  ; // uint32 — has-bit 11
inline constexpr std::ptrdiff_t flags                  = 0x70  ; // uint32 — has-bit 12 — SpawnGroupFlags_t
inline constexpr std::ptrdiff_t tickcount              = 0x74  ; // int32 — has-bit 13
inline constexpr std::ptrdiff_t manifestloadpriority   = 0x78  ; // int32 — has-bit 14
inline constexpr std::ptrdiff_t worldgroupid           = 0x7C  ; // uint32 — has-bit 15
inline constexpr std::ptrdiff_t manifestincomplete     = 0x80  ; // bool — has-bit 16
inline constexpr std::ptrdiff_t leveltransition        = 0x81  ; // bool — has-bit 17
inline constexpr std::ptrdiff_t creationsequence       = 0x84  ; // uint32 — has-bit 18
inline constexpr std::ptrdiff_t spawngroupparenthandle = 0x88  ; // uint32 — has-bit 19
} // namespace CNETMsg_SpawnGroup_Load
