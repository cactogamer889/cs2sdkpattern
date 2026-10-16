// centitymsg.h  ·  CS2 build 14191  ·  cs2-sdk.com
// Base entity message — carries a target_entity handle.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CEntityMsg {

// instance:  base of entity-targeted protobuf messages

// --- fields ---
inline constexpr std::ptrdiff_t target_entity = 0x18  ; // uint32 — has-bit 0 — uint32
} // namespace CEntityMsg
