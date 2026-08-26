#pragma once

#include <cstdint>
#include <cstddef>
#include "cs2_movement_services.hpp"

class ConVar {
public:
    float GetFloat();
};

extern ConVar sv_gravity;

struct CGlobalVarsBase {
    float real_time;                // 0x00
    int32_t frame_count;            // 0x04
    char pad_08[8];                 // 0x08
    int32_t max_clients;            // 0x10
    char pad_14[32];                // 0x14
    float interval_per_tick;        // 0x34
};

extern CGlobalVarsBase* gpGlobals;

class CPlayer_WaterServices : public CPlayerPawnComponent {
public:
};

class CCSPlayer_WaterServices : public CPlayer_WaterServices {
public:
    char pad_40[8];                 // 0x40
    float m_flWaterJumpTime;        // 0x48
    Vector m_vecWaterJumpVel;       // 0x4C
    float m_flSwimSoundTime;        // 0x58
};

struct CMoveData {
    char pad_00[56];                    // 0x00
    Vector m_vecVelocity;               // 0x38
    char pad_44[196];                   // 0x44
    Vector m_vecContinousAcceleration;  // 0x108
};

class C_BaseEntity {
public:
    char pad_00[1296];              // 0x00
    Vector m_vecBaseVelocity;       // 0x510
    char pad_51C[72];               // 0x51C
    float m_flActualGravityScale;   // 0x564
};

class C_BasePlayerPawn : public C_BaseEntity {
public:
    char pad_568[3224];             // 0x568
    CCSPlayer_WaterServices* m_pWaterServices; // 0x1200
};

namespace CBaseEntity {
    inline Vector* GetBaseVelocity(C_BasePlayerPawn* pPlayer, float* pOutVelocity) {
        Vector* pBaseVel = &pPlayer->m_vecBaseVelocity;
        pOutVelocity[0] = pBaseVel->x;
        pOutVelocity[1] = pBaseVel->y;
        pOutVelocity[2] = pBaseVel->z;
        return pBaseVel;
    }

    inline void SetBaseVelocity(C_BasePlayerPawn* pPlayer, const float* pNewVelocity) {
        Vector* pBaseVel = &pPlayer->m_vecBaseVelocity;
        pBaseVel->x = pNewVelocity[0];
        pBaseVel->y = pNewVelocity[1];
        pBaseVel->z = pNewVelocity[2];
    }
}

int64_t PostGravityUpdate(CPlayer_MovementServices* pMovementServices, CMoveData* pMoveData, const char* pszContext);

namespace CCSPlayerMovementServices {
    inline int64_t AddGravity(CPlayer_MovementServices* pMovementServices, CMoveData* pMoveData) {
        C_BasePlayerPawn* pPlayerPawn = (C_BasePlayerPawn*)pMovementServices->m_pOuter;
        if (!pPlayerPawn)
            return 0;

        CCSPlayer_WaterServices* pWaterServices = pPlayerPawn->m_pWaterServices;
        
        if (!pWaterServices || pWaterServices->m_flWaterJumpTime == 0.0f) {
            if (!pPlayerPawn)
                return 0;

            float flGravityScale = pPlayerPawn->m_flActualGravityScale;
            float flGravityValue = sv_gravity.GetFloat() * flGravityScale;

            pMoveData->m_vecVelocity.z -= flGravityValue * gpGlobals->interval_per_tick;
            pMoveData->m_vecContinousAcceleration.z -= flGravityValue;

            if (!pPlayerPawn)
                return 0;

            float vecBaseVelocityOut[3];
            CBaseEntity::GetBaseVelocity(pPlayerPawn, vecBaseVelocityOut);
            
            pMoveData->m_vecVelocity.z += vecBaseVelocityOut[2] * gpGlobals->interval_per_tick;
            pMoveData->m_vecContinousAcceleration.z += vecBaseVelocityOut[2];

            if (!pPlayerPawn)
                return 0;

            float vecBaseVelocityTemp[3] = { vecBaseVelocityOut[0], vecBaseVelocityOut[1], 0.0f };
            CBaseEntity::SetBaseVelocity(pPlayerPawn, vecBaseVelocityTemp);

            return PostGravityUpdate(pMovementServices, pMoveData, "AddGravity");
        }

        return (int64_t)pPlayerPawn;
    }
}
