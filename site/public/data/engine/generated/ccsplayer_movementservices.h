#pragma once

// generated from cs2-sdk dump — build 14201
// Per-player movement services (CCSPlayer_MovementServices). Holds input button state, duck, ladder, jump/stamina and ground/move vectors. Not a schema singleton — read via CBasePlayerPawn + m_pMovementServices.
#include <cstddef>
#include <cstdint>

class CCSPlayer_MovementServices {
public:
	CBasePlayerPawn*             m_pOuter              ; // 0x38 — owning pawn
	uint32                       m_nImpulse            ; // 0x48 — impulse command
	CInButtonState               m_nButtons            ; // 0x50 — down/pressed/released button masks
	uint64                       m_nQueuedButtonDownMask; // 0x70 — queued subtick button-down mask
	uint64                       m_nQueuedButtonChangeMask; // 0x78 — queued subtick button-change mask
	uint64                       m_nButtonDoublePressed; // 0x80 — double-press mask
	uint32                       m_nLastCommandNumberProcessed; // 0x190 — last processed command number
	float                        m_flCmdForwardMove    ; // 0x1B0 — forward move for current cmd
	float                        m_flCmdLeftMove       ; // 0x1B4 — left move for current cmd
	Vector                       m_vecLastMovementImpulses; // 0x1E0 — last movement impulse
	CCSPlayerAnimationState*     m_AnimationState      ; // 0x310 — animation state pointer
	bool                         m_bDucked             ; // 0x408 — ducking
	float                        m_flDuckAmount        ; // 0x40C — duck progress
	float                        m_flDuckSpeed         ; // 0x410 — duck speed
	float                        m_flStamina           ; // 0x69C — stamina
	uint32                       m_nLastJumpTick       ; // 0x708 — last jump tick
	float                        m_flLastJumpFrac      ; // 0x70C — last jump fraction
	Vector                       m_vecForward          ; // 0x65C — forward vector
	Vector                       m_vecLeft             ; // 0x668 — left vector
	Vector                       m_vecUp               ; // 0x674 — up vector
};
