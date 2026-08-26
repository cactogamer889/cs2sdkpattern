#pragma once

#include <cstdint>
#include <cstddef>

struct Vector2D {
    float x, y;
};

struct Vector {
    float x, y, z;
};

struct QAngle {
    float x, y, z;
};

struct CInButtonState {
    uint64_t m_nValue;          // 0x00
    uint64_t m_nValuePressed;   // 0x08
    uint64_t m_nValueReleased;  // 0x10
    char pad_18[0x8];           // 0x18
};

class CPlayerPawnComponent {
public:
    virtual void* GetSchemaClassBinding();  // 0x00
    void* __m_pChainEntity;                 // 0x08
    char pad_10[0x28];                      // 0x10
    class C_BasePlayerPawn* m_pOuter;       // 0x38
};

class CPlayer_MovementServices : public CPlayerPawnComponent {
public:
    char pad_40[0x8];                               // 0x40
    uint32_t m_nImpulse;                            // 0x48
    char pad_4C[0x4];                               // 0x4C
    CInButtonState m_nButtons;                      // 0x50
    uint64_t m_nQueuedButtonDownMask;               // 0x70
    uint64_t m_nQueuedButtonChangeMask;             // 0x78
    uint64_t m_nButtonDoublePressed;                // 0x80
    char pad_88[0x8];                               // 0x88
    uint64_t m_pButtonPressedCmdNumber[32];         // 0x90
    uint32_t m_nLastCommandNumberProcessed;         // 0x190
    char pad_194[12];                               // 0x194
    uint64_t m_nToggleButtonDownMask;               // 0x1A0
    char pad_1A8[8];                               // 0x1A8
    float m_flCmdForwardMove;                       // 0x1B0
    float m_flCmdLeftMove;                          // 0x1B4
    float m_flCmdUpMove;                            // 0x1B8
    float m_flMaxspeed;                             // 0x1BC
    float m_arrForceSubtickMoveWhen[4];             // 0x1C0
    char pad_1D0[16];                              // 0x1D0
    Vector m_vecLastMovementImpulses;               // 0x1E0
    char pad_1EC[92];                               // 0x1EC
};

class CPlayer_MovementServices_Humanoid : public CPlayer_MovementServices {
public:
    char pad_248[16];                               // 0x248
    float m_flStepSoundTime;                        // 0x258
    float m_flFallVelocity;                         // 0x25C
    Vector m_groundNormal;                          // 0x260
    float m_flSurfaceFriction;                      // 0x26C
    uint32_t m_surfaceProps;                        // 0x270
    char pad_274[12];                               // 0x274
    uint32_t m_nStepside;                           // 0x280
    char pad_284[4];                                // 0x284
};

class CCSPlayer_MovementServices : public CPlayer_MovementServices_Humanoid {
public:
    char pad_288[136];                                              // 0x288
    class CCSPlayerAnimationState* m_AnimationState;                // 0x310
    char pad_318[216];                                              // 0x318
    bool m_bUsingGroundTopologyOffset;                             // 0x3F0
    char pad_3F1[3];                                                // 0x3F1
    float m_flUsingGroundTopologyOffsetTransitionSmoothing;         // 0x3F4
    Vector m_vecLadderNormal;                                       // 0x3F8
    uint32_t m_nLadderSurfacePropIndex;                            // 0x404
    bool m_bDucked;                                                 // 0x408
    char pad_409[3];                                                // 0x409
    float m_flDuckAmount;                                           // 0x40C
    float m_flDuckSpeed;                                            // 0x410
    bool m_bDuckOverride;                                           // 0x414
    bool m_bDesiresDuck;                                            // 0x415
    bool m_bDucking;                                                // 0x416
    char pad_417[1];                                                // 0x417
    float m_flDuckRootOffset;                                       // 0x418
    float m_flDuckViewOffset;                                       // 0x41C
    float m_flLastDuckTime;                                         // 0x420
    float m_flBombPlantViewOffset;                                  // 0x424
    char pad_428[8];                                                // 0x428
    Vector2D m_vecLastPositionAtFullCrouchSpeed;                    // 0x430
    bool m_duckUntilOnGround;                                       // 0x438
    bool m_bHasWalkMovedSinceLastJump;                              // 0x439
    bool m_bInStuckTest;                                            // 0x43A
    char pad_43B[525];                                              // 0x43B
    uint32_t m_nTraceCount;                                         // 0x648
    uint32_t m_StuckLast;                                           // 0x64C
    bool m_bSpeedCropped;                                           // 0x650
    char pad_651[3];                                                // 0x651
    uint32_t m_nOldWaterLevel;                                      // 0x654
    float m_flWaterEntryTime;                                       // 0x658
    Vector m_vecForward;                                            // 0x65C
    Vector m_vecLeft;                                               // 0x668
    Vector m_vecUp;                                                 // 0x674
    uint32_t m_nGameCodeHasMovedPlayerAfterCommand;                 // 0x680
    float m_fStashGrenadeParameterWhen;                             // 0x684
    uint64_t m_nButtonDownMaskPrev;                                 // 0x688
    bool m_bUseFrictionStashedSpeed;                                // 0x690
    char pad_691[3];                                                // 0x691
    float m_flUseFrictionStashedSpeedUntilFrac;                     // 0x694
    float m_flFrictionStashedSpeed;                                 // 0x698
    float m_flStamina;                                              // 0x69C
    float m_flHeightAtJumpStart;                                    // 0x6A0
    float m_flMaxJumpHeightThisJump;                                // 0x6A4
    float m_flMaxJumpHeightLastJump;                                // 0x6A8
    float m_flStaminaAtJumpStart;                                   // 0x6AC
    float m_flVelMulAtJumpStart;                                    // 0x6B0
    float m_flAccumulatedJumpError;                                 // 0x6B4
    char m_LegacyJump[24];                                          // 0x6B8
    char m_ModernJump[24];                                          // 0x6D0
    char pad_6E8[32];                                               // 0x6E8
    uint32_t m_nLastJumpTick;                                       // 0x708
    float m_flLastJumpFrac;                                         // 0x70C
    float m_flLastJumpVelocityZ;                                    // 0x710
    bool m_bJumpApexPending;                                        // 0x714
    float m_flTicksSinceLastSurfingDetected;                        // 0x718
    bool m_bWasSurfing;                                             // 0x71C
    char pad_71D[143];                                              // 0x71D
    Vector2D m_vecWalkWishVel;                                      // 0x7AC
    char pad_7B4[2084];                                             // 0x7B4
    bool m_bHasEverProcessedCommand;                                // 0xFD8
};
