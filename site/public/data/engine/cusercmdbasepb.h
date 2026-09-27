// cusercmdbasepb.h  ·  CS2 build 14185  ·  cs2-sdk.com
// Wrapper that holds a pointer to CBaseUserCmdPB. The outermost user-command envelope before CSGOUserCmdPB adds CS2-specific fields.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CUserCmdBasePB {

// instance:  protobuf envelope — sizeof 0x20

// --- fields ---
inline constexpr std::ptrdiff_t base = 0x18  ; // CBaseUserCmdPB* — has-bit 0 — message pointer
} // namespace CUserCmdBasePB
