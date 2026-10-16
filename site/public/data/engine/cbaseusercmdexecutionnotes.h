// cbaseusercmdexecutionnotes.h  ·  CS2 build 14191  ·  cs2-sdk.com
// Execution notes attached to CBaseUserCmdPB when the command is ignored or filtered.
// Reverse-engineered from protobuf; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CBaseUserCmdExecutionNotes {

// instance:  CBaseUserCmdPB.execution_notes (+0x48)

// --- fields ---
inline constexpr std::ptrdiff_t ignored_reason = 0x18  ; // string_t* — has-bit 0 — string
} // namespace CBaseUserCmdExecutionNotes
