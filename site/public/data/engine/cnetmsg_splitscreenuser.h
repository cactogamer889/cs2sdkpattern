// cnetmsg_splitscreenuser.h  ·  CS2 build 14191  ·  cs2-sdk.com
// Split-screen user notification. Tells which local slot a subsequent message applies to.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CNETMsg_SplitScreenUser {

// instance:  sent when splitscreen context changes

// --- fields ---
inline constexpr std::ptrdiff_t slot = 0x18  ; // int32 — has-bit 0 — slot index
} // namespace CNETMsg_SplitScreenUser
