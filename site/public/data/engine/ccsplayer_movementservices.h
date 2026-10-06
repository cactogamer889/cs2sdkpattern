// ccsplayer_movementservices.h  ·  CS2 build 14189  ·  cs2-sdk.com
// Per-player movement services (CCSPlayer_MovementServices). Holds input button state, duck, ladder, jump/stamina and ground/move vectors. Not a schema singleton — read via CBasePlayerPawn + m_pMovementServices.
// Reverse-engineered from client.dll; offsets drift between builds — re-verify after a CS2 update.
#pragma once
#include <cstddef>
#include <cstdint>

namespace CCSPlayer_MovementServices {

// instance:  CBasePlayerPawn.m_pMovementServices (schema CPlayerPawnComponent + 0x38 m_pOuter)

// --- fields ---
inline constexpr std::ptrdiff_t m_pOuter                      = 0x38  ; // CBasePlayerPawn* — owning pawn
inline constexpr std::ptrdiff_t m_nImpulse                    = 0x48  ; // uint32 — impulse command
inline constexpr std::ptrdiff_t m_nButtons                    = 0x50  ; // CInButtonState — down/pressed/released button masks
inline constexpr std::ptrdiff_t m_nQueuedButtonDownMask       = 0x70  ; // uint64 — queued subtick button-down mask
inline constexpr std::ptrdiff_t m_nQueuedButtonChangeMask     = 0x78  ; // uint64 — queued subtick button-change mask
inline constexpr std::ptrdiff_t m_nButtonDoublePressed        = 0x80  ; // uint64 — double-press mask
inline constexpr std::ptrdiff_t m_nLastCommandNumberProcessed = 0x190 ; // uint32 — last processed command number
inline constexpr std::ptrdiff_t m_flCmdForwardMove            = 0x1B0 ; // float — forward move for current cmd
inline constexpr std::ptrdiff_t m_flCmdLeftMove               = 0x1B4 ; // float — left move for current cmd
inline constexpr std::ptrdiff_t m_vecLastMovementImpulses     = 0x1E0 ; // Vector — last movement impulse
inline constexpr std::ptrdiff_t m_AnimationState              = 0x310 ; // CCSPlayerAnimationState* — animation state pointer
inline constexpr std::ptrdiff_t m_bDucked                     = 0x408 ; // bool — ducking
inline constexpr std::ptrdiff_t m_flDuckAmount                = 0x40C ; // float — duck progress
inline constexpr std::ptrdiff_t m_flDuckSpeed                 = 0x410 ; // float — duck speed
inline constexpr std::ptrdiff_t m_flStamina                   = 0x69C ; // float — stamina
inline constexpr std::ptrdiff_t m_nLastJumpTick               = 0x708 ; // uint32 — last jump tick
inline constexpr std::ptrdiff_t m_flLastJumpFrac              = 0x70C ; // float — last jump fraction
inline constexpr std::ptrdiff_t m_vecForward                  = 0x65C ; // Vector — forward vector
inline constexpr std::ptrdiff_t m_vecLeft                     = 0x668 ; // Vector — left vector
inline constexpr std::ptrdiff_t m_vecUp                       = 0x674 ; // Vector — up vector
} // namespace CCSPlayer_MovementServices
