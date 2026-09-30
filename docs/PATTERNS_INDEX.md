# Patterns index

Total: 850 · found: 850 · missing: 0 · pending dump: 0

Regenerate after every dump: `python tools/gen_pattern_index.py`.
Each entry keeps the exact needle + evidence + last known RVA, so a stale
pattern can be re-derived from bytes instead of starting blind.

## animationsystem.dll (8)

### AccumulateSequence
- found · rva `0x474880` · va `0x7FFB69154880` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 48 89 74 24 20 57 48 83 EC 70 48 8B D9 48 8B FA 48 8B 49 08 48 85 C9 0F 84`
- evidence: added 14183: alias of same fn @0x474880 in this build

### AnimationSystem_Update
- found · rva `0x67210` · va `0x7FFB68D47210` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 81 EC 00 01 00 00 48 8B D9 48 85 C9 0F 84 ? ? ? ? 48 83 39 00`

### CalcAutoplaySequences
- found · rva `0x474E10` · va `0x7FFB69154E10` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 48 89 7C 24 18 41 56 48 83 EC 50 48 8B F2 0F 29 7C 24 30 48 8B F9 41 8B D0 48 8B 49 08 0F`
- evidence: added 14183: n=1 @0x474E10

### CAnimationSystem_FrameUpdate
- found · rva `0x6B720` · va `0x7FFB68D4B720` · resolve `NONE` · extra `0x0`
- aliases: rawFrameUpdate
- prototype: `void __fastcall sub_18008B530(__int64 a1)`
- needle: `48 89 4C 24 08 55 53 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 C8 EB FF FF B8 38 15 00 00`
- evidence: ============================================================================
- evidence: animationsystem.dll
- evidence: ============================================================================

### CBoneSetup_AccumulatePose
- found · rva `0x474880` · va `0x7FFB69154880` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 48 89 74 24 20 57 48 83 EC 70 48 8B D9 48 8B FA 48 8B 49 08 48 85 C9 0F 84`
- evidence: added 14183: n=1 @0x474880

### IKConstraint_Init
- found · rva `0x52AD20` · va `0x7FFB6920AD20` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 48 8B D9 48 8B D1 48 8D 0D ?? ?? ?? ?? E8 ?? ?? ?? ?? 85 C0 75 35 B9 18 00 00`
- evidence: added 14183: n=1 @0x52AD20

### pAnimationSystemUtils
- found · rva `0x83F6B8` · va `0x7FFB6951F6B8` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8D 05 ? ? ? ? C3 CC CC CC CC CC CC CC CC 48 83 EC 28 48 8B CA 48 8D 15`

### ShouldUpdateSequences
- found · rva `0x12F940` · va `0x7FFB68E0F940` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18014F0A0(__int64 a1, __int64 a2, __int64 a3)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC 20 49 8B 40 48`

## client.dll (608)

### ActionAbandonOngoingMatch
- found · rva `0xF7A9D0` · va `0x7FFB3E3DA9D0` · resolve `NONE` · extra `0x0`
- needle: `40 57 48 83 EC ? 33 FF`

### ActionAcknowledgePenalty
- found · rva `0xF7AB00` · va `0x7FFB3E3DAB00` · resolve `NONE` · extra `0x0`
- needle: `E9 ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? 48 89 5C 24 ? 48 89 74 24 ? 57 48 81 EC ? ? ? ? 41 8B D9`

### ActionMatchmaking
- found · rva `0xF7AE70` · va `0x7FFB3E3DAE70` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 55 57 41 56 48 81 EC ? ? ? ? 48 8B 0D`

### ActionReconnectToOngoingMatch
- found · rva `0xF7B8B0` · va `0x7FFB3E3DB8B0` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? F6 05 ? ? ? ? ? 74 ? 48 8B 0D`

### AddNametagEntity
- found · rva `0x802910` · va `0x7FFB3DC62910` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_1807C4700(__int64 a1, __int64 a2)`
- needle: `40 55 53 56 48 8D AC 24 ? ? ? ? 48 81 EC ? ? ? ? 48 8B DA`
- evidence: ============================================================================
- evidence: client.dll
- evidence: ============================================================================

### AddStattrakEntity
- found · rva `0x8033B0` · va `0x7FFB3DC633B0` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_1807C51A0(__int64 a1, __int64 a2)`
- needle: `48 89 5C 24 ? 55 56 57 41 54 41 55 41 56 41 57 48 8D 6C 24 ? 48 81 EC 40 01 00 00 48 8B DA`

### AimCSTask_SetupSolver
- found · rva `0x7102A0` · va `0x7FFB3DB702A0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 55 53 57 48 8B EC 48 83 EC 60 49 8B D8 48 8B F9 48 85 D2 0F 84`
- evidence: added 14183: n=1 @0x70F9C0

### angle_writer
- found · rva `0xB86340` · va `0x7FFB3DFE6340` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC 20 48 8B EA 48 8D 59 20 48 8B F9 48 8D 71 40`
- evidence: added 14183: external sig, n=1 @0xB84970 (writes arg QAngle triple [src+0/4/8] to obj+0x18/1C/20 with per-axis change bits at obj+0x10; sole caller CCSGOInput::CreateMovePre, call at 0xB65080)

### AnimGraphRebuild
- found · rva `0x934FA0` · va `0x7FFB3DD94FA0` · resolve `NONE` · extra `0x0`
- needle: `40 55 56 48 83 EC 28 4C 89 74 24 58`

### AnimLayerWorker
- found · rva `0x177A770` · va `0x7FFB3EBDA770` · resolve `NONE` · extra `0x0`
- needle: `4C 89 44 24 18 53 56 57 48 81 EC 10 01 00 00 F3 0F 10 41 10 48 8B F1 0F 2E 41 14`
- evidence: added 14183: old prologue dead; tail anchor unique, fn start 0x17770D0

### AnimTickUpdate
- found · rva `0x35A740` · va `0x7FFB3D7BA740` · resolve `NONE` · extra `0x0`
- aliases: AnimSystem_Tick
- prototype: `void __fastcall AnimTickUpdate(__int64 a1, unsigned int a2)`
- needle: `89 54 24 10 48 89 4C 24 08 55 57 41 54 41 55 41 57 48 8D AC 24 ?? ?? ?? ?? B8 ?? ?? ?? ?? E8 ?? ?? ?? ?? 48 2B E0 4C 8B E9`
- evidence: AnimTickUpdate re-derived (build 14185): real target = CAnimGraphGameSystem::AnimTickUpdate
- evidence: (sub_18035A740, xref of string "AnimTickUpdate" @0x181aff9b8; the per-frame animation tick that
- evidence: drives per-player UpdateClientSideAnimation). The old 14183 needle (published as AnimSystem_Tick)
- evidence: pointed at a family of ~200
- evidence: identical schema-global finalizer thunks (g_pMemAlloc Free + flag clear), never a tick.
- evidence: n=1 @0x35A740, derived via tools/make_needle.py

### ApplyAnimGraphPose
- found · rva `0xABF3C0` · va `0x7FFB3DF1F3C0` · resolve `NONE` · extra `0x0`
- prototype: `bool(__fastcall*)(void* skel, void* pose)`
- needle: `40 57 41 55 41 56 48 83 EC 30 48 8B FA 4C 8B F1 48 85 D2 0F 84 ?? ?? ?? ?? 83 7A 38 00 0F 84 ?? ?? ?? ?? 48 8B 81`

### ApplyEconCustomization
- found · rva `0x8224C0` · va `0x7FFB3DC824C0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1807A8A90(__int64 a1, char a2)", // Tightened: 2→1 match`
- needle: `48 89 5C 24 08 57 48 83 EC 20 8B FA 48 8B D9 E8 ? ? ? ? 48 8B CB E8 ? ? ? ? 48 85 C0`

### AutoMakeUserCmd
- found · rva `0x944E50` · va `0x7FFB3DDA4E50` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ? ? ? ? 48 89 44 24 40 48 8D 4D F0`

### AutowallInit
- found · rva `0x96C500` · va `0x7FFB3DDCC500` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180746DB0(__int64 a1)`
- needle: `40 53 48 83 EC 20 48 8B D9 48 81 C1 ? ? ? ? E8 ? ? ? ? 48 8B CB E8`

### AutowallTraceData
- found · rva `0x3030` · va `0x7FFB3D463030` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_1809CD0E0(__int64 *a1, int *a2, __int64 a3, __int64 a4, _BYTE *a5, int a6)`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57 48 81 EC F0 04 00 00 49 8B F0 48 8B EA 44 8B C1 33 D2 B9 FF FF 1F 00 49 8B F9 FF 15 ? ? ? ?`

### AutowallTracePos
- found · rva `0xB1D880` · va `0x7FFB3DF7D880` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180807780(__int64 a1, __int64 a2)`
- needle: `40 55 56 41 54 41 55 41 57 48 8B EC 48 83 EC 70 48 8B F1 4C 8B FA 48 81 C1 00 06 00 00 E8 ? ? ? ? 49 8B D7 48 8B CE E8 ? ? ? ? 48 8B 4E 10`

### base_fire_guns_get_inaccuracy
- found · rva `0x805897` · va `0x7FFB3DC65897` · resolve `NONE` · extra `0x0`
- needle: `48 8B 06 45 33 C0 33 D2 48 8B CE 0F 28 F8 FF 90 F8 0C 00 00 44 8B 45 ? 48 8D 55 ? 49 8B CE 0F 28 F0 E8 ? ? ? ?`

### base_fire_guns_get_inaccuracy_alt
- found · rva `0x80C85B` · va `0x7FFB3DC6C85B` · resolve `NONE` · extra `0x0`
- needle: `49 8B 0F 45 33 C0 33 D2 44 0F 28 C0 4C 8B 89 F8 0C 00 00 49 8B CF 41 FF D1 44 8B 45 ? 48 8D 55 ?`

### BoneMerge
- found · rva `0x9D0160` · va `0x7FFB3DE30160` · resolve `NONE` · extra `0x0`
- needle: `40 55 56 57 41 54 41 55 41 56 41 57 48 83 EC 50 48 8D 6C 24 50 80 A1 06 01 00 00 FB 4C 8B F9 80`
- evidence: added 14183: n=1 @0x9CE7C0

### BulkRegenIterator
- found · rva `0x805A61` · va `0x7FFB3DC65A61` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18078E570(char a1)`
- needle: `57 48 83 EC 40 0F B6 F9 E8 ? ? ? ? 48 85 C0 0F 84`

### button_flag_handler
- found · rva `0x17A8960` · va `0x7FFB3EC08960` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 66 44 89 44 24 ? 57 48 83 EC 20 48 8B D9 49 8B F9 48 8B 49 08 48 8B 01 FF 90 28 07 00 00`
- evidence: added 14183: external sig, n=1 @0x17A52C0 (CPanel2D panel-event setter handler, panel2d.cpp)

### button_state_alloc
- found · rva `0x9803F2C` · va `0x7FFB46C63F2C` · resolve `REL32_1` · extra `0x-80`
- aliases: subtick_move_alloc
- needle: `48 8B 54 CA 08 8D 41 01 89 47 08 EB 16 48 8B 0F E8 ?? ?? ?? ?? 48 8B D0 48 8B CF`

### C_BaseEntity_ComputeHitboxSurroundingBox
- found · rva `0x936240` · va `0x7FFB3DD96240` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_1808F2520(__int64 a1, unsigned __int64 *a2, float *a3)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 55 41 56 41 57 48 8D AC 24 ? ? ? ? B8 ? ? ? ? E8 ? ? ? ? 48 2B E0 48 8B FA`

### C_BaseEntity_GetBoneIdByName
- found · rva `0x9532F0` · va `0x7FFB3DDB32F0` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_18090F4D0(__int64 a1, __int64 a2)`
- needle: `E8 ? ? ? ? 48 8B CF 85 C0 78 ? 44 8B C0`

### C_BaseEntity_GetHitBoxSet
- found · rva `0x941200` · va `0x7FFB3DDA1200` · resolve `NONE` · extra `0x0`
- aliases: GetHitboxSet, oGetHitboxSet
- prototype: `__int64 __fastcall sub_1808FD710(__int64 a1, unsigned int a2)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 81 EC ? ? ? ? 8B DA 48 8B F9 E8 ? ? ? ? 48 8B F0`

### C_BaseEntity_ProcessInterpolatedList
- found · rva `0xB05D40` · va `0x7FFB3DF65D40` · resolve `NONE` · extra `0x0`
- aliases: process_interpolated_list
- needle: `4C 8B DC 49 89 5B 10 49 89 6B 18 49 89 73 20 57 41 54 41 57 48 83 EC ? 49 C7 43 B0 ? ? ? ?`
- evidence: ── Patterns ported from upstream ──────────────────────────────────────────

### C_BaseEntity_RestoreData
- found · rva `0xB0AD50` · va `0x7FFB3DF6AD50` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180A71610(__int64 a1, const char *a2, unsigned int a3, int a4)`
- needle: `40 55 53 56 41 54 41 57 48 8D AC 24 20 FF FF FF 48 81 EC E0 01 00 00 48 8B D9 45 8B E1 48 8B 89`

### C_BaseEntity_SaveData
- found · rva `0xB0AF60` · va `0x7FFB3DF6AF60` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180A71820(_QWORD *a1, const char *a2, __int64 a3, int a4, int a5, unsigned int a6, __int64 a7)`
- needle: `48 8B C4 55 56 57 41 56 41 57 48 8D A8 E8 FD FF FF 48 81 EC F0 02 00 00 48 83 B9 A0 05 00 00 00`

### C_BaseEntity_StartParticleSystem
- found · rva `0xE5D740` · va `0x7FFB3E2BD740` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 55 48 8B EC 48 83 EC 40 E8 ? ? ? ? 48 8D 05 ? ? ? ? 33 DB 48 8D 15`

### C_BaseEntity_UpdateBodyGroupChoice
- found · rva `0x9550D0` · va `0x7FFB3DDB50D0` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_180911290(__int64 a1)`
- needle: `E8 ? ? ? ? 48 8B 9C 24 ? ? ? ? 4C 8B B4 24 ? ? ? ? 48 83 C4`

### C_CSWeaponBase_GetEconWpnData
- found · rva `0x80D140` · va `0x7FFB3DC6D140` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180795180(__int64 a1)`
- needle: `40 53 48 83 EC 40 48 8B D9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 48 85 C0 75 ? 48 8B 43 10`

### C_CSWeaponBase_UpdateCompositeMaterial
- found · rva `0x14E4250` · va `0x7FFB3E944250` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_181420500(__int64 *a1, char a2)`
- needle: `E8 ? ? ? ? 48 8D 8B ? ? ? ? 48 89 BC 24`

### C_CSWeaponBase_UpdateCompositeMaterialSet
- found · rva `0x803ED0` · va `0x7FFB3DC63ED0` · resolve `NONE` · extra `0x0`
- aliases: weapon_update_skin
- prototype: `void __fastcall sub_1807C5CA0(__int64 a1, char a2)`
- needle: `40 55 53 41 57 48 8D AC 24 00 FE ? ?`

### C_CSWeaponBaseGun_GetInaccuracy
- found · rva `0x80DBE0` · va `0x7FFB3DC6DBE0` · resolve `NONE` · extra `0x0`
- aliases: get_inaccuracy
- needle: `48 89 5C 24 10 55 56 57 48 81 EC B0 00 00 00 44 0F 29 84 24 80 00 00 00`
- evidence: restored 7291792 original concrete (proto sub_1807CE850); n=1 @0x80C310, same fn as CCSWeaponBase_GetInaccuracy mask -> class-variant alias rows

### C_CSWeaponBaseGun_GetSpread
- found · rva `0x80DBE0` · va `0x7FFB3DC6DBE0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 55 56 57 48 81 EC ? ? ? ? 44 0F 29 84 24 80 00 00 00 49 8B F0 48 8B EA 48 8B F9 E8 ? ? ? ? 48 8B`

### C_EconEntity_BuildLegacyWeaponSkinMaterial
- found · rva `0xA8F80` · va `0x7FFB3D508F80` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall C_EconEntity_BuildLegacyWeaponSkinMaterial(__int64 a1, __int64 a2)`
- needle: `4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D ?? ?? ?? ?? 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 41 B8 03 00 00 00 BA FF FF FF FF 0F 11 4C 24 47 0F 11 44 24 57 49 89 43 B0 49 89 43 B8 49 89 43 C0 49 89 43 C8 49 89 43 D0 41 88 43 E8 49 89 43 E0 66 45 89 43 D8 E8 ?? ?? ?? ?? 48 8D 44 24 30 C6 44 24 34 01 45 33 C9 48 89 44 24 20 41 B8 02 20 00 00 C7 44 24 37 FF FF FF FF 48 8D 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? E8 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? 48 81 C4 B8 00 00 00 E9 ?? ?? ?? ??`
- evidence: 14184: rel32/rip disps masked (25/09 build moved them); n=1 @0xA8F80, lea rdx -> "weapon_skin_force_legacy".

### C_EconEntity_BuildModernWeaponSkinMaterial
- found · rva `0xE40650` · va `0x7FFB3E2A0650` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180DBE160(__int64 a1, _QWORD *a2, __int64 a3, int a4, char a5, char a6, __int64 a7)`
- needle: `48 85 C9 0F 84 ? ? 00 00 48 8B C4 48 89 50 10 48 89 48 08 55 41 55 41 56 41 57 48 8D A8 ? ? FF FF`

### C_EconItemView_GetBasePlayerWeaponVData
- found · rva `0x7CE2C0` · va `0x7FFB3DC2E2C0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180791CC0(__int64 a1)`
- needle: `48 81 EC ? ? ? ? 48 85 C9 75 ? 33 C0 48 81 C4 ? ? ? ? C3 48 89 9C 24`

### C_EconItemView_GetStaticData
- found · rva `0x118DC10` · va `0x7FFB3E5EDC10` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1810F4AF0(__int64 a1)`
- needle: `40 56 48 83 EC ? 48 89 5C 24 ? 48 8B F1 48 8B 1D ? ? ? ? 48 85 DB 75 ? B9 ? ? ? ? 48 89 7C 24 ? E8 ? ? ? ? 33 FF 48 8B D8 48 85 C0 74 ? 48 8D 05 ? ? ? ? 48 89 7B ? B9 ? ? ? ? 48 89 03 E8 ? ? ? ? 48 85 C0 74 ? 48 8B C8 E8 ? ? ? ? 48 8B F8 48 8D 05 ? ? ? ? 48 89 7B ? 48 89 03 EB ? 48 8B DF 48 8B 7C 24 ? 48 89 1D ? ? ? ? 48 8B 4B ? 48 8B 5C 24 ? 48 85 C9 75`

### CacheParticleEffect
- found · rva `0x7CB410` · va `0x7FFB3DC2B410` · resolve `NONE` · extra `0x0`
- aliases: particle_create_effect
- needle: `4C 8B DC 53 48 81 EC ? ? ? ? F2 0F 10 05`

### CalcSpread
- found · rva `0xAF2320` · va `0x7FFB3DF52320` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC 40 F2 0F 10 05 ? ? ? ? 48 8B DA 8B 05`

### CalculateInterpolation
- found · rva `0x15DC1A0` · va `0x7FFB3EA3C1A0` · resolve `REL32_1` · extra `0x0`
- aliases: calculate_interpolation
- prototype: `int *__fastcall sub_1814C7E70(__int64 a1, int *a2)`
- needle: `E8 ? ? ? ? 8B 45 ? 3B 45 60 75 04 32 D2 EB 09 BA 01 00 00 00 41 0F 4C D5 C0 EA 07 84 D2 0F 85 87`

### CalculateShootPosition
- found · rva `0x80EC50` · va `0x7FFB3DC6EC50` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 56 57 41 56 48 83 EC ? 44 8B 92`

### CalculateWorldSpaceBones
- found · rva `0xAA1530` · va `0x7FFB3DF01530` · resolve `NONE` · extra `0x0`
- aliases: CalcWorldSpaceBones
- prototype: `void __fastcall sub_180A0B070(__int64 a1, unsigned int a2)`
- needle: `48 89 4C 24 ? 55 53 56 57 41 54 41 55 41 56 41 57 B8 ? ? ? ? E8 ? ? ? ? 48 2B E0 48 8D 6C 24 ? 48 8B 81`

### CalcViewmodel
- found · rva `0x8CF610` · va `0x7FFB3DD2F610` · resolve `NONE` · extra `0x0`
- aliases: get_viewmodel_offsets
- prototype: `void __fastcall sub_18084F430(__int64 a1, float *a2, float *a3)`
- needle: `40 55 53 56 41 56 41 57 48 8B EC`

### CalcViewmodelTransform_v2
- found · rva `0x10C1930` · va `0x7FFB3E521930` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_18102DA40(__int64 a1, float *a2, __int64 a3)`
- needle: `40 55 56 41 56 48 8B EC 48 83 EC 70 44 8B 89 20 05 00 00 4D 8B F0 48 8B F2 41 83 F9 FF 0F 84`

### CalcViewmodelView
- found · rva `0xD0F3E0` · va `0x7FFB3E16F3E0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180C6BF20(__int64 a1, __int64 a2, _DWORD *a3)`
- needle: `40 53 48 83 EC 60 48 8B 41 08 49 8B D8 8B 48 30 48 C1 E9 0C F6 C1 01 0F 85 48 01 00 00 41 B8 07`

### CAM_Think
- found · rva `0xB63030` · va `0x7FFB3DFC3030` · resolve `NONE` · extra `0x0`
- needle: `40 55 53 56 57 41 57 48 8D AC 24 ?? ?? ?? ?? 48 81 EC ?? ?? ?? ?? 48 63 DA 48 8B F9 48 69 F3 ?? ?? ?? ?? 4C 8B FB 48 83 BC 0E ?? ?? ?? ?? 00 74 ?? 8B D3 48 81 C4 ?? ?? ?? ?? 41 5F 5F 5E 5B 5D E9 ?? ?? ?? ?? 8B 8C 0E ?? ?? ?? ?? 4C 89 B4 24 ?? ?? ?? ?? 45 33 F6 83 E9 01 74 ?? 83 F9 01 75 ?? 44 88 B4 3E ?? ?? ?? ?? 44 89 B4 3E`

### CAM_ThinkReturn
- found · rva `0x34354F` · va `0x7FFB3D7A354F` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180335540(__int64 a1, _DWORD *a2)`
- needle: `BA ? ? ? ? FF 15 ? ? ? ? 84 C0 0F 84 ? ? ? ? F6 47 38 01 0F 84 ? ? ? ? F7 47 04 ? ? ? ? 75 ? 33 C9 EB ? 48 8B 4F 08 8B 47 10 4C 8D 47 10 48 85 F6 0F 84 ? ? ? ? 2B 47 24 4C 8D 47 10 48 63 D0 48 03 D1 48 0F 44 D6 F6 47 38 01 74 ? 0F B6 42 03 88 44 24 50 0F B6 42 02 88 44 24 51 0F B6 42 01 88 44 24 52 0F B6 02 88 44 24 53 8B 44 24 50 89 06 B0 01 41 83 00 04 48 83 C4 38 5F 5E C3 48 85 D2 74 ? 48 3B F2 74 ? 8B 02 89 06 83 47 10 04 4C 8D 47 10 B0 01 48 83 C4 38 5F 5E C3 F7 47 04 ? ? ? ? 75 ? 33 C9 EB ? 48 8B 4F 08 8B 47 10 4C 8D 47 10 2B 47 24 48 98 8B 0C 08 89 0E 41 83 00 04 B0 01 48 83 C4 38 5F 5E C3 33 C9 89 0E 32 C0 48 83 C4 38 5F 5E C3 CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC 48 89 5C 24 08`

### CAttributeStringFill
- found · rva `0xF70E10` · va `0x7FFB3E3D0E10` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_180EAEC20(__int64 a1, __int64 a2)`
- needle: `E8 ? ? ? ? 41 83 CF 08`

### CAttributeStringInit
- found · rva `0x5E8330` · va `0x7FFB3DA48330` · resolve `REL32_1` · extra `0x0`
- prototype: `_QWORD *__fastcall sub_1805F86B0(_QWORD *a1, __int64 a2, char a3)`
- needle: `E8 ? ? ? ? 48 8D 05 ? ? ? ? 48 89 7D ? 48 89 45 ? 49 8D 4F`

### CBaseEntity_ChangeModel
- found · rva `0x964D70` · va `0x7FFB3DDC4D70` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1808DB1C0(__int64 a1, __int64 a2)`
- needle: `40 53 48 83 EC ? 48 8B D9 4C 8B C2 48 8B 0D ? ? ? ? 48 8D 54 24`

### CBaseEntity_TakeDamageOld
- found · rva `0x22E270` · va `0x7FFB3D68E270` · resolve `NONE` · extra `0x0`
- prototype: `unsigned __int64 __fastcall sub_1802305F0(__int64 a1, __int64 a2, __int64 **a3)`
- needle: `40 55 53 56 57 41 54 48 8D 6C 24 ? 48 81 EC ? ? ? ? 4D 8B E0 48 8B FA 48 8B F1 E8 ? ? ? ?`

### CBaseModelEntity_SetBodyGroup
- found · rva `0x963A40` · va `0x7FFB3DDC3A40` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_18091F7B0(__int64 thisPtr, int iGroup, int iValue)`
- needle: `85 D2 0F 88 ? ? ? ? 55 56 57 48 83 EC ? 41 8B E8 4C 89 B4 24 ? ? ? ? 8B FA 48 8B F1 E8 ? ? ? ?`

### CBufferStringInit
- found · rva `0x1978EE0` · va `0x7FFB3EDD8EE0` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_1817E29D0(__int64 a1, const char *a2)`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 8B 41 ? 48 8D 79`

### CCSGO_HudChat_OnSayText2
- found · rva `0x11A5C90` · va `0x7FFB3E605C90` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_1810C3D50(int a1, __int64 a2)`
- needle: `48 89 5C 24 08 55 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 70 F3 FF FF 48 81 EC 90 0D 00 00 81 A5 DC 0C 00 00 FF FF 0F FF 33 F6 8B 5A 6C 48 8B`

### CCSGOHudVote_OnVoteResult
- found · rva `0xEAF160` · va `0x7FFB3E30F160` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180E14250(__int64 a1, int a2, const char *a3, int a4, __int64 a5)`
- needle: `48 89 5C 24 08 48 89 74 24 20 55 57 41 56 48 8B EC 48 83 EC ? 48 8B 02 48 8B F1 48 8B CA 48 8B FA FF 50 08 48 8D 15 ?`

### ccsgoinput_get_sample
- found · rva `0xB71600` · va `0x7FFB3DFD1600` · resolve `NONE` · extra `0x0`
- aliases: csgo_input
- needle: `4C 8B C1 85 D2 74 08 48 8D 05 ? ? ? ? C3 8B`

### CCSGOInput_ProcessInput
- found · rva `0xB7C9E0` · va `0x7FFB3DFDC9E0` · resolve `NONE` · extra `0x0`
- aliases: CCSGOInput::ProcessInput, csgo_input
- needle: `85 D2 0F 85 14 05 00 00 48 8B C4 55 53 41 57 48 8D 68 A1 48 81 EC D0 00 00 00 0F 29 78 B8`

### ccsgoinput_store_sample
- found · rva `0xB81460` · va `0x7FFB3DFE1460` · resolve `NONE` · extra `0x0`
- aliases: csgo_input
- needle: `85 D2 75 3D 48 63 81 50 0B 00 00 F2 41 0F 10 00`

### CCSInventoryManager_EquipItemInLoadout
- found · rva `0x83B740` · va `0x7FFB3DC9B740` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_1807C2150(_QWORD *a1, unsigned int a2, int a3, unsigned __int64 a4)`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 89 54 24 ? 57 41 54 41 55 41 56 41 57 48 83 EC ? 0F B7 FA`

### CCSInventoryManager_Get
- found · rva `0x83FD60` · va `0x7FFB3DC9FD60` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 *sub_1808008F0()`
- needle: `E8 ? ? ? ? 48 8B D8 E8 ? ? ? ? 8B 70`

### CCSPlayer_MovementServices_CheckJumpButton
- found · rva `0x8C3F00` · va `0x7FFB3DD23F00` · resolve `NONE` · extra `0x0`
- aliases: CheckJumpButton
- prototype: `void __fastcall sub_180B0D130(__int64 a1, __int64 a2, __int64 a3)`
- needle: `40 55 53 56 57 41 56 41 57 48 8D 6C 24 D1 48 81 EC ? ? ? ? 8B 9A`

### CCSPlayer_ProcessForceSubtickMoves
- found · rva `0xA6BCE0` · va `0x7FFB3DECBCE0` · resolve `NONE` · extra `0x0`
- aliases: ProcessForceSubtickMoves
- prototype: `void *__fastcall sub_180A15A90(int a1)`
- needle: `40 55 53 48 8D AC 24 78 FF FF FF 48 81 EC 88 01 00 00 8B 15 ? ? ? ? 48 8B D9 65 48 8B 04 25 58 00 00 00 B9 68 00 00 00 48 8B 04 D0 8B 04 01 39 05 ? ? ? ? 0F 8F 36 0E 00 00`

### CCSPlayer_QueueForceSubtickMove
- found · rva `0xA60820` · va `0x7FFB3DEC0820` · resolve `NONE` · extra `0x0`
- prototype: `__int64 *__fastcall sub_180A0A890(void)`
- needle: `48 83 EC 28 8B 0D ? ? ? ? 65 48 8B 04 25 58 00 00 00 BA 68 00 00 00 48 8B 04 C8 8B 04 02 39 05 ? ? ? ? 0F 8F 82`

### CCSPlayer_RunCommand_Context
- found · rva `0xA72E70` · va `0x7FFB3DED2E70` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_1809DBAF0(__int64 a1, __int64 a2)`
- needle: `48 8B C4 48 81 EC C8 00 00 00 48 89 58 10 48 89 68 18 48 8B EA 48 89 70 20 48 8B F1 48 89 78 F8`

### CCSPlayer_ThirdPersonReset
- found · rva `0xB630D1` · va `0x7FFB3DFC30D1` · resolve `NONE` · extra `0x0`
- needle: `44 38 71 58 75 ? 44 88 B4 3E`

### CCSPlayerInventory_GetItemInLoadout
- found · rva `0x83D510` · va `0x7FFB3DC9D510` · resolve `NONE` · extra `0x0`
- prototype: `__int64 *__fastcall sub_1807C3D70(__int64 a1, unsigned int a2, unsigned int a3)`
- needle: `40 55 48 83 EC ? 49 63 E8`

### CCSWeaponBase_GetInaccuracy
- found · rva `0x80DBE0` · va `0x7FFB3DC6DBE0` · resolve `NONE` · extra `0x0`
- aliases: PointerToGetInaccuracyFunction
- needle: `48 89 5C 24 ? 55 56 57 48 81 EC ? ? ? ? 44`
- evidence: restored 7291792 original mask; n=1 @0x80C310 (same fn as C_CSWeaponBaseGun_GetInaccuracy -> alias)

### CEconItem_SerializeToProtoBufItem
- found · rva `0x1174D70` · va `0x7FFB3E5D4D70` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1810DA780(__int64 a1, __int64 a2)`
- needle: `40 55 56 48 83 EC ? 48 8B 41 ? 48 8B F2`

### CEconItemCreateInstance
- found · rva `0x10D5E40` · va `0x7FFB3E535E40` · resolve `NONE` · extra `0x0`
- prototype: `uintptr_t __cdecl CEconItemCreateInstance()`
- needle: `48 83 EC 28 B9 48 00 00 00 E8 ? ? ? ? 48 85 C0`

### CEconItemSchema_GetAttributeDefinitionByName
- found · rva `0x112A240` · va `0x7FFB3E58A240` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18104CEA0(__int64 a1, unsigned __int8 *a2)`
- needle: `48 89 5C 24 10 48 89 6C 24 18 57 41 56 41 57 48 83 EC 60 48 8D 05`

### CEconItemSchema_GetAttributeDefinitionInterface
- found · rva `0x112A220` · va `0x7FFB3E58A220` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_181091260(__int64 a1, int a2)`
- needle: `E8 ? ? ? ? 48 85 C0 74 ? E8 ? ? ? ? 0F B7 14 3B 48 8B C8 E8 ? ? ? ? 0F B6 48`

### CEconItemView_ConstructPaintKit
- found · rva `0x118A4B0` · va `0x7FFB3E5EA4B0` · resolve `NONE` · extra `0x0`
- aliases: CEconItemView::ConstructPaintKit
- prototype: `char __fastcall sub_1810F4E90(__int64 a1)`
- needle: `48 89 5C 24 ? 56 48 83 EC ? 48 8B 01 FF 50 18 48 8B 1D ? ? ? ? 8B F0 48 85 DB`

### CEconItemView_GetCustomPaintKitIndex
- found · rva `0x118A550` · va `0x7FFB3E5EA550` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1810A8A60(__int64 *a1)`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 8B 15 ? ? ? ? 48 8B F9 65 48 8B 04 25 ? ? ? ? B9 ? ? ? ? 48 8B 04 D0 8B 04 01 39 05 ? ? ? ? 0F 8F ? ? ? ? E8 ? ? ? ? 8B 58 ? 39 1D ? ? ? ? 74 ? E8 ? ? ? ? 48 8B 15 ? ? ? ? 48 8B C8 E8 ? ? ? ? 48 89 05 ? ? ? ? 89 1D ? ? ? ? EB ? 48 8B 05 ? ? ? ? 48 85 C0 74`

### CEconItemView_UpdateSubclass
- found · rva `0x208750` · va `0x7FFB3D668750` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_1803AF4F0(__int64 a1)`
- needle: `4C 8B DC 53 48 81 EC ? ? ? ? 48 8B 41 10 48 8B D9 8B 50 30 C1 EA 04 F6 C2 01 0F 85`

### CEntitySystem_QueuePostDataUpdates
- found · rva `0x15B9E20` · va `0x7FFB3EA19E20` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 40 80 B9 ? ? ? ? 00`

### CGameEntitySystem_GetLocalPlayerController
- found · rva `0x96B260` · va `0x7FFB3DDCB260` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_180926920(int a1)`
- needle: `E8 ? ? ? ? 48 8B E8 48 85 C0 74 ? 33 DB 39 1D`
- evidence: --- Andromeda-CS2-Base additions (client.dll, verified 07/11/2026) --------

### CGameSceneNode_BuildBoneMergeWork
- found · rva `0x9D0160` · va `0x7FFB3DE30160` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_18093FA40(__int64 a1, _QWORD *a2, char a3)`
- needle: `40 55 56 57 41 54 41 55 41 56 41 57 48 83 EC 50 48 8D 6C 24 50 80 A1 06 01 00 00 FB 4C 8B F9 80`

### CGameSceneNode_PerformBatchedInvalidatePhysicsRecursive
- found · rva `0x9CEE90` · va `0x7FFB3DE2EE90` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_18093E660(char a1)`
- needle: `40 53 48 81 EC ? ? ? ? 84 C9`

### CGameSceneNode_StartHierarchicalAttachment
- found · rva `0xA17C10` · va `0x7FFB3DE77C10` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 48 89 74 24 20 57 41 54 41 55 41 56 41 57 48 83 EC 30 48 8B F9 8B`

### CGameTrace_TraceShape_Client
- found · rva `0xA1A6A0` · va `0x7FFB3DE7A6A0` · resolve `NONE` · extra `0x0`
- prototype: `bool __fastcall sub_1809CD1E0(__int64 **a1, __int64 a2, float *a3, __int64 a4, _BYTE *a5, __int64 a6)`
- needle: `48 89 54 24 10 48 89 4C 24 08 55 53 56 57 41 54 41 56 41 57 48 8D AC 24 ? ? ? ? B8`

### CGCClientSystem_GetInstance
- found · rva `0x11113E0` · va `0x7FFB3E5713E0` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 8B D8 85 C0 74 34 E8`

### CGlowProperty_OnGlowTypeChanged
- found · rva `0xBABFA0` · va `0x7FFB3E00BFA0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180B0CD90(__int64 a1)`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B 05 ? ? ? ? 48 8B D9 F3 0F 10 41 4C`

### ChangeModel
- found · rva `0x964D70` · va `0x7FFB3DDC4D70` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 48 8B D9 4C 8B C2 48 8B 0D ? ? ? ? 48 8D 54 24`

### ChangeTeammateColor
- found · rva `0xF84720` · va `0x7FFB3E3E4720` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 28 8B 0D ?? ?? ?? ?? 65 48 8B 04 25 58 00 00 00 BA 68 00 00 00 48 8B 04 C8 8B 04 02 39 05 ?? ?? ?? ?? 7F 6E`
- evidence: 14184: guard needle re-derived n=1 @0xF84720 = handler registered as "ChangeTeammateColor":
- evidence: script-binding block lea rax,[handler] @0xFD1E8E, name xref @0xFD1EA8 -> str 0x1CF3E00.

### CheckParameters
- found · rva `0x8C4E60` · va `0x7FFB3DD24E60` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 55 53 56 57 41 56 41 57 48 8D 68 ?? 48 81 EC ?? ?? ?? ??`
- evidence: n=1 @0x8C4E60: z=clamp(1+vz*0.0005,0.2,1); m=min(1,tick*0.015625*1.1111894+z*z); *(a2+288)=m*speed_bound

### CInputPtrGlobal
- found · rva `0x2238450` · va `0x7FFB3F698450` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ? ? ? ? 4C 8D 47 14`

### ClearHUDWeaponIcon
- found · rva `0xEA8650` · va `0x7FFB3E308650` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_180DEDDD0(__int64 a1, int a2, __int64 a3)`
- needle: `E8 ? ? ? ? 8B F8 C6 84 24 ? ? ? ? ?`

### Client_DispatchSpawn
- found · rva `0x15E84D0` · va `0x7FFB3EA484D0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1814D5B10(_QWORD *a1, __int64 a2, __int64 a3, __int64 a4)`
- needle: `4C 8B DC 55 56 48 83 EC 78 49 8B 68 08 48 8B F1 48 85 ED 0F 84 72 01 00 00 49 89 5B 08 49 8D 4B`

### Client_GetParticleManager
- found · rva `0x9E3E90` · va `0x7FFB3DE43E90` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall Client_GetParticleManager()`
- needle: `48 8B 05 ? ? ? ? C3 ? ? ? ? ? ? ? ? 48 89 5C 24 ? 57 B8`
- evidence: --- message (2).txt additions (verified with IDA/Hex-Rays, build 14178) ---

### client_set_signon_state
- found · rva `0xB6DD00` · va `0x7FFB3DFCDD00` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 48 89 6C 24 20 57 48 83 EC 40 48`

### ClientModeCSNormal_OnEvent
- found · rva `0xD00150` · va `0x7FFB3E160150` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180C5C660(__int64 a1, KeyValues *a2)`
- needle: `40 53 57 48 81 EC 78 02 00 00 48 8B CA 48 8B FA`

### ClipRayToEntity
- found · rva `0xA003C0` · va `0x7FFB3DE603C0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 89 58 18 55 56 57 41 54 41 56 48 83 EC 60 48 89 50 08 45 8B F1 48 8D B1 28 21 00 00 4D 8B E0 48 8B DA 48 8B F9 48 85 D2 74 ? 4C 8B C6`

### CloneCUserCmd
- found · rva `0x93EFA0` · va `0x7FFB3DD9EFA0` · resolve `NONE` · extra `0x0`
- needle: `40 53 57 41 55 48 83 EC 30 48 8B 02 48 8B F9`

### CLoopModeGame_OnPostDataUpdate
- found · rva `0xA3F620` · va `0x7FFB3DE9F620` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 18 55 57 41 56 48 8B EC 48 83 EC 50 45 8B F1 48 8B FA 48 8B F1 45 85`

### CloseSession
- found · rva `0xF84D40` · va `0x7FFB3E3E4D40` · resolve `NONE` · extra `0x0`
- needle: `48 8B 0D ? ? ? ? ? ? ? 48 FF A0 ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? C2 00 00 ? ? ? ? ? ? ? ? ? ? ? ? ? 48 63 C2`

### CNmClip_GetPose
- found · rva `0x1392B00` · va `0x7FFB3E7F2B00` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 48 89 74 24 20 57 48 83 EC 40 8B 59 08 0F 57 C0 FF CB 66 0F 6E CA`

### CommandCloseOut
- found · rva `0xB6CF80` · va `0x7FFB3DFCCF80` · resolve `NONE` · extra `0x0`
- needle: `85 D2 0F 85 ?? ?? ?? ?? 48 89 5C 24 10 56 48 83 EC 30 48 8B F1 48 89 7C 24 40 8B CA 8B DA E8 ?? ?? ?? ?? 48 8B F8 48 85 C0 0F 84 ?? ?? ?? ?? 48 8B C8 E8 ?? ?? ?? ??`

### CompositeMaterialInputLooseVariable_AddToTail
- found · rva `0x801290` · va `0x7FFB3DC61290` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ? ? ? ? 0F 28 B4 24 ? ? ? ? 4C 39 A5`

### ComputeRandomSeed
- found · rva `0xD23910` · va `0x7FFB3E183910` · resolve `NONE` · extra `0x0`
- aliases: compute_random_seed
- prototype: `__int64 __fastcall sub_180C7E2D0(__int64 a1, __int64 a2, int a3)`
- needle: `48 89 5C 24 ? 57 48 81 EC ? ? ? ? ? ? ? ? 48 8D 8C 24`

### ConCommand_firstperson
- found · rva `0xB646B0` · va `0x7FFB3DFC46B0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 sub_180B07860()`
- needle: `48 83 EC 28 48 8B 0D ? ? ? ? 48 8D 54 24 30 48 8B 01 FF 90 ? ? ? ? 83 7C 24 30 00 75 ? 48 8B 05 ? ? ? ? C6 80 29 02 00 00 00 C7 80 A8 06 00 00 00`

### ConCommand_thirdperson
- found · rva `0xB64790` · va `0x7FFB3DFC4790` · resolve `NONE` · extra `0x0`
- prototype: `__int64 sub_180B07940()`
- needle: `48 83 EC 38 48 8B 0D ? ? ? ? 48 8D 54 24 ? 48 8B 01 FF 90 10 03 00 00 83 7C 24 ? 00 0F 85 ? ? ? ? 4C 8B 05 ? ? ? ? 41 8B 80 50 0B 00 00`

### ConstructInput
- found · rva `0xD02390` · va `0x7FFB3E162390` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 4C 89 40 18 48 89 48 08 55 53 57 41 55 48 8D A8 08 FF FF FF 48 81 EC D8 01 00 00 48 89 70 10 4D 8B E8 4C 89 60 D8 8B DA 4C 89 70 D0 45`

### ConstructInputData
- found · rva `0xDAB2C0` · va `0x7FFB3E20B2C0` · resolve `NONE` · extra `0x0`
- needle: `48 8B 81 C0 00 00 00 48 63 D2 48 8B 04 D0 C3`
- evidence: Tightened: 7→1

### ConvarGet
- found · rva `0x19A996C` · va `0x7FFB3EE09970` · resolve `NONE` · extra `0x4`
- prototype: `__int64 __fastcall sub_181862260(__int64 a1, int a2)`
- needle: `FF 24 ? CC 4C 8B 49 08 49 8B 49 30 4D 8D 41 58 48 0F BA E1 0F 72 08 85 D2 7F 4A`

### CooldownIsPermanent
- found · rva `0xF84EF0` · va `0x7FFB3E3E4EF0` · resolve `NONE` · extra `0x0`
- needle: `8B 0D ? ? ? ? 8D 41 ? A9`

### CPanel_Constructor
- found · rva `0xEDD170` · va `0x7FFB3E33D170` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 30 48 8B F1 48 8B FA B9 50 00 00 00 E8 ? ? ? ? 48 8B D8 48 85 C0 74 68`

### CPlantedC4_StartDefuse
- found · rva `0xCB13F0` · va `0x7FFB3E1113F0` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180C44270(__int64 a1)`
- needle: `48 89 4C 24 08 55 56 41 54 41 55 41 56 48 8D 6C 24 ? 48 81 EC ? ? ? ? 4C 8D A9 ? ? ? ? 45 33 F6 45 8B 4D 00`

### CPrediction_Update
- found · rva `0xBF3810` · va `0x7FFB3E053810` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180B4DA50(__int64 thisptr, int reason)`
- needle: `48 8B C4 89 50 10 48 89 48 08 55 53 56 57 41 56 48 8D A8 18 FF FF FF`

### CreateBaseTypeCache
- found · rva `0x16236D0` · va `0x7FFB3EA836D0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_181555D90(__int64 a1, unsigned int a2)`
- needle: `40 57 48 83 EC ? 4C 8B 49 ? 44 8B D2 4C 63 41 ? 48 8B F9 4F 8D 1C C1 49 8B C3`

### CreateEconItem
- found · rva `0x10D5E40` · va `0x7FFB3E535E40` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 28 B9 48 00 00 00 E8 ? ? ? ? 48 85`

### CreateEntityByClassName
- found · rva `0x177E986` · va `0x7FFB3EBDE986` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_181604AB0(__int64 a1, int a2, __int64 a3, __int64 a4)`
- needle: `4C 8D 05 ? ? ? ? 4C 8B CF BA 03 00 00 00 FF 15 ? ? ? ? EB ? 0F B7 C8 48`

### CreateInterface
- found · rva `0x19C88D0` · va `0x7FFB3EE288D0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall CreateInterface(__int64 a1, _DWORD *a2)`
- needle: `4C 8B 0D ? ? ? ? 4C 8B D2 4C 8B D9 4D 85 C9 74 ? 49 8B 41 08`

### CreateMove
- found · rva `0xCFA9B0` · va `0x7FFB3E15A9B0` · resolve `NONE` · extra `0x0`
- prototype: `double __fastcall sub_180C5E7F0(__int64 a1, unsigned int a2, __int64 a3)`
- needle: `48 89 5C 24 18 55 57 41 56 48 8D 6C 24 ?? 48 81 EC B0 00 00 00 8B 01 48 8B F9 81 4A 10 00 02 00 00 45 0F B6 F0 8B 4A 10`

### CreateMovePre
- found · rva `0xB663E0` · va `0x7FFB3DFC63E0` · resolve `NONE` · extra `0x0`
- needle: `85 D2 0F 85 ? ? ? ? 48 8B C4 44 88 40 18 89 50 10 48 89 48 08 55 53 56 41 54 48 8D A8 18 FF FF FF 48 81 EC C8 01 00 00 48 8B F1 48 89 78 D8`

### CreateNewSubtickMoveStep
- found · rva `0x4F6D20` · va `0x7FFB3D956D20` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_1804B1D80(__int64 a1)`
- needle: `E8 ? ? ? ? 48 8B D0 48 8B CE E8 ? ? ? ? 48 8B C8`

### CreateParticleEffect
- found · rva `0xA12650` · va `0x7FFB3DE72650` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180987020(int a1, int a2, int a3, __int64 a4, int a5)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? F3 0F 10 1D ? ? ? ? 41 8B F8 8B DA 4C 8D 05`

### CreateSession
- found · rva `0xFF37D0` · va `0x7FFB3E4537D0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 56 57 41 56 48 83 EC 70 48 8B F9 49 8B D9 48 8B 0D ?? ?? ?? ?? 49 8B E8 4C 8B F2 48 8B 01`

### CreateSharedObjectSubclassEconItem
- found · rva `0x10D5E40` · va `0x7FFB3E535E40` · resolve `NONE` · extra `0x0`
- prototype: `__int64 sub_18103E3E0()`
- needle: `48 83 EC ? B9 ? ? ? ? E8 ? ? ? ? 48 85 C0 74 ? 48 8D 0D ? ? ? ? C7 40`

### CreateSOSubclassEconItem
- found · rva `0x10D5E40` · va `0x7FFB3E535E40` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 28 B9 48 00 00 00 E8 ? ? ? ? 48 85`

### CreateSubtickMoveStep
- found · rva `0x4F6D20` · va `0x7FFB3D956D20` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ? ? ? ? 48 8B D0 49 8D 4E ? E8 ? ? ? ? 4C 8B C8 4C 8D 43 ? 49 8B D1 48 8B CE E8 ? ? ? ? 48 8B D8 48 85 C0 0F 84 ? ? ? ? 48 3B 06 0F 83 ? ? ? ? 0F B7 00 66 C7 45 ? ? ? 66 3B 45 ? 74 ? E9 ? ? ? ? 40 80 FF ? 0F 85 ? ? ? ? 41 83 4E`

### CreateTrace
- found · rva `0x883B00` · va `0x7FFB3DCE3B00` · resolve `NONE` · extra `0x0`
- aliases: oCreateTrace
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 41 56 41 57 48 83 EC ? ? ? ? ? 4D 8D 71`

### CS2ItemEditor_BuildTemplateMaterialFromFile
- found · rva `0x8014A0` · va `0x7FFB3DC614A0` · resolve `NONE` · extra `0x0`
- prototype: `CKeyValues_Data *__fastcall sub_1813BCA50(__int64 a1, const char *a2)`
- needle: `48 85 C9 0F 84 ? ? ? ? 48 8B C4 55 53 56 48 8D A8 D8 FE FF FF 48 81 EC ? ? ? ? F7 02 FF FF FF 3F 48 8B DA 48 8B`

### CSBaseGunFireData
- found · rva `0x15FADA0` · va `0x7FFB3EA5ADA0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_1814E8140(__int64 a1)`
- needle: `48 8B C4 55 53 56 57 41 54 41 55 41 56 41 57 48 8D 68 A8 48 81 EC ? ? ? ? 4C 8B 69`

### csgo_input
- found · rva `0x2575BB0` · va `0x7FFB3F9D5BB0` · resolve `RIPREL_7` · extra `0x0`
- needle: `84 C0 74 0C 48 8D 0D ?? ?? ?? ?? E8 ?? ?? ?? ??`

### CSkeletonInstance_CalcWorldSpaceBones
- found · rva `0xAA1530` · va `0x7FFB3DF01530` · resolve `NONE` · extra `0x0`
- needle: `48 89 4C 24 ? 55 53 56 57 41 54 41 55 41 56 41 57 B8 ? ? ? ? E8 ? ? ? ? 48 2B E0 48 8D 6C 24 ? 48 8B 81`

### CSkeletonInstance_GetTransformsForHitboxList
- found · rva `0xAB1130` · va `0x7FFB3DF11130` · resolve `NONE` · extra `0x0`
- aliases: get_transforms_for_hitbox_list
- prototype: `char __fastcall sub_180A59120(__int64 a1, __int64 a2, int *a3)`
- needle: `48 89 5C 24 20 55 56 57 41 54 41 55 48 81 EC D0 00 00 00 49 63 30 4D 8B E0 48 8B EA 48 8B D9`

### CSkeletonInstance_OnBodyGroupChoiceChanged
- found · rva `0xABC120` · va `0x7FFB3DF1C120` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180A64200(__int64 a1, __int64 a2, int a3, _DWORD *a4)`
- needle: `48 89 5C 24 08 57 48 83 EC ? 49 63 D8 49 8B F9 45 85 C0 78 20 3B 99 ? ? ? ? 7D 18 48 8B 81`

### CSkeletonInstance_OnSkeletonModelChanged
- found · rva `0xABC310` · va `0x7FFB3DF1C310` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180A25520(__int64 a1, __int64 a2, __int64 *a3)`
- needle: `49 8B 00 48 89 81 B8 00 00 00 C6 81 B0 00 00 00 01 C3`

### CSkeletonInstance_PostDataUpdate
- found · rva `0xABD3D0` · va `0x7FFB3DF1D3D0` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180A264B0(__int64 a1, __int64 a2, __int64 a3)`
- needle: `48 8B C4 4C 89 40 18 89 50 10 55 57 48 8D A8 68 FE FF FF 48 81 EC 88 02 00 00 48 89 70 E0 48 8B`

### CSkeletonInstance_SetMaterialGroup
- found · rva `0xAC3480` · va `0x7FFB3DF23480` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180A6B670(__int64 a1, unsigned int a2)`
- needle: `3B 91 ? ? ? ? 74 ? 89 91 ? ? ? ? 48 8B 81 ? ? ? ? 48 85 C0 74 ? 48 8B 0D ? ? ? ? 44 8B C2 48 8B D0`

### CSkeletonInstance_SetMeshGroupMask
- found · rva `0xACCB00` · va `0x7FFB3DF2CB00` · resolve `NONE` · extra `0x0`
- aliases: CSkeletonInstance::SetMeshGroupMask
- prototype: `__int64 __fastcall sub_180A2DB50(__int64 a1, __int64 a2)`
- needle: `40 53 48 83 EC 20 4C 8B 02 48 8B D9`

### CSource2Client_Shutdown
- found · rva `0xB82250` · va `0x7FFB3DFE2250` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180B25380()`
- needle: `48 8B C4 48 81 EC ? ? ? ? 8B 0D ? ? ? ? BA 02 00 00 00 48 89 58 08 48 89 70 F0 48 89 78 E8`

### cubemap_fog_render_data
- found · rva `0x230280` · va `0x7FFB3D690280` · resolve `NONE` · extra `0x0`
- needle: `40 55 56 57 41 56 48 8D 6C 24 ?? 48 81 EC ?? 00 00 00 48 8B F1 49 8B F8 ?? ?? ?? ?? ?? ?? ?? 4C 8B F2`

### cubemap_fog_sky_material_access
- found · rva `0x1FCC50` · va `0x7FFB3D65CC50` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 7C 24 10 55 48 8D AC 24 ?? ?? FF FF 48 81 EC ?? ?? 00 00 33 FF C6 44 24 20 00 48 8D 05 ?? ?? ?? ?? 48 89 7C 24 28 0F 57 C0 48 89 05 ?? ?? ?? ?? BA F7 C0 60 74`

### CUserCmd_ParseSubtickDuration
- found · rva `0xAF800` · va `0x7FFB3D50F800` · resolve `NONE` · extra `0x0`
- needle: `40 55 48 8D AC 24 70 FD FF FF 48 81 EC 90 03 00 00 F2 0F 10 05 ? ? ? ? 48 8D 05`

### CUserCmd_ParseSubtickFraction
- found · rva `0xAFB40` · va `0x7FFB3D50FB40` · resolve `NONE` · extra `0x0`
- needle: `40 55 48 8D AC 24 40 FE FF FF 48 81 EC C0 02 00 00 F2 0F 10 05 ? ? ? ? 48 8D 05`

### CUserCmd_Reset
- found · rva `0xAC0B20` · va `0x7FFB3DF20B20` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 48 8B 01 48 8B D9 FF 50 18 48 8B C8 48 8B 10 FF 52 18 48 8B 03 48 8B CB C7 43 08 00 00 00 00 48 83 C4 20 5B 48 FF 60 38`

### CUtlVector_CompositeMaterialInput_AddToTail
- found · rva `0x8012E2` · va `0x7FFB3DC61290` · resolve `NONE` · extra `0x-52`
- prototype: `__int64 __fastcall sub_180789C50(int *a1, __int64 a2)`
- needle: `41 B9 88 02 00 00 8B 57 14 81 E2 FF FF FF 3F 8D 71 01 44 8B C6 FF 15`

### DamageFeedbackEmitter
- found · rva `0x8A0B60` · va `0x7FFB3DD00B60` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_18085EE50(__int64 a1, _QWORD *a2, __int64 a3)`
- needle: `40 55 41 54 41 55 41 56 41 57 48 8D AC 24 ? ? ? ? 48 81 EC ? ? ? ? 48 83 79 38 00 45 0F B6 E0 4C 8B FA`

### DestroyParticle
- found · rva `0x9D69C0` · va `0x7FFB3DE369C0` · resolve `NONE` · extra `0x0`
- aliases: particle_destroy_effect
- prototype: `void __fastcall sub_1809463E0(__int64 a1, __int64 a2, unsigned __int8 a3, char a4)`
- needle: `83 FA ? 0F 84 ? ? ? ? 41 54`

### Desync_SyncFields
- found · rva `0x4A08F0` · va `0x7FFB3D9008F0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 48 89 74 24 20 55 57 41 54 41 56 41 57 48 8D AC 24 30 FF FF FF 48 81 EC`
- evidence: added 14183: external sig, n=1 @0xBAF030 (validates CHandle at this+0x530 via entity list w/ -1/-2 sentinels + serial match, resolved entity must equal expected ptr, queries virtual [vft+0x250], updates cache at this+0x534; 14 call sites)
- evidence: added 14183: user rva 0x4A0800 (-16), pdata start 0x4A0810

### DispatchEffect
- found · rva `0x1227330` · va `0x7FFB3E687330` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18035A570(__int64 a1, __int64 a2)`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 48 8B F9 48 8B DA 48 8D 4C 24`

### DispatchSpawn_caller
- found · rva `0x15E84D0` · va `0x7FFB3EA484D0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1814D5B10(_QWORD *a1, __int64 a2, __int64 a3, __int64 a4)`
- needle: `4C 8B DC 55 56 48 83 EC 78 49 8B 68 08 48 8B F1 48 85 ED 0F 84 72 01 00 00`

### DispatchUpdateOnRemove
- found · rva `0x15E5F70` · va `0x7FFB3EA45F70` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 74 24 18 48 89 7C 24 20 55 41 56 41 57 48 8B EC 48 83 EC 60 48 8D B9 80 00 00 00 45 33 FF 4D 8B F0`

### DoJump
- found · rva `0x8E8820` · va `0x7FFB3DD48820` · resolve `NONE` · extra `0x0`
- needle: `40 55 56 57 41 56 48 8D 6C 24 ?? 48 81 EC ?? ?? ?? ?? 4C`
- evidence: --- appendix jump chain (bhop doc), verified n=1 @anchor on build 14186 ---
- evidence: n=1 @0x8E8820: six early-out gates (pawn==2/bad handle/timer>1.0/no ground keeps usable/standing/window), speed_bound² reject, ALPHA vel.xy<-landed vel, BETA landed+1tick, usable=-1024, tail -> PostTakeoffClamp; sole xref from DECIDE (CheckJumpButton) 0x1808C43EA

### draw_flash_effect
- found · rva `0x11D74B0` · va `0x7FFB3E6374B0` · resolve `NONE` · extra `0x0`
- aliases: DrawFlashEffect
- needle: `85 D2 0F 88 ?? ?? ?? ?? 48 89 4C 24 ?? 55 56`

### draw_legs
- found · rva `0x11D5A70` · va `0x7FFB3E635A70` · resolve `NONE` · extra `0x0`
- needle: `4C 8B DC 55 53 56 57 41 57 49 8D AB ?? FB FF FF`

### draw_overhead
- found · rva `0xB00C70` · va `0x7FFB3DF60C70` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ?? 48 8B D9 83 FA ?? 75 ??`
- evidence: restored 7291792 original (f244c12 wrongly copied RegenerateWeaponSkin's needle -> 0x53860); external DrawOverhead sig n=1 @0xAFF2A0 (= Pascal DrawOverhead row)

### DrawCrosshair
- found · rva `0x11D0F30` · va `0x7FFB3E630F30` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 4C 89 40 18 48 89 50 10 48 89 48 08 55 53 56 57 41 56 48 8D A8 ?? ?? FF FF 48 81 EC F0 08 00 00 4C 89 60 D0 48 8D 35 ?? ?? ?? ??`

### DrawLegs
- found · rva `0x11D5A70` · va `0x7FFB3E635A70` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_1810F0410(__int64 *a1, __int64 *a2, __int64 a3, __int64 a4, __int64 a5)`
- needle: `4c 8b dc 55 53 56 57 41 57 49 8d ab ?? ?? ff ff 48 81 ec ?? ?? 00 00 8b 42 24 4d 8b f9 f2 0f 10 42 1c 49 8b f8`

### DrawOverHead
- found · rva `0xB00C70` · va `0x7FFB3DF60C70` · resolve `NONE` · extra `0x0`
- aliases: draw_overhead
- prototype: `unsigned __int8 __fastcall sub_180A66CF0(__int64 a1, unsigned int a2)`
- needle: `40 53 48 83 EC ? 48 8B D9 83 FA ? 75 ? 48 8B 0D ? ? ? ? 48 8D 54 24 ? 48 8B 01 FF 90 ? ? ? ? 8B 10`

### DrawOverhead
- found · rva `0xB00C70` · va `0x7FFB3DF60C70` · resolve `NONE` · extra `0x0`
- aliases: draw_overhead
- needle: `40 53 48 83 EC ? 48 8B D9 83 FA ? 75`

### DrawScopeOverlay
- found · rva `0x11F9AD0` · va `0x7FFB3E659AD0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 89 70 18 55 57 41 54 41 55 41 56 48 8D 68 A1 48 81 EC B0 00 00 00 0F 29 70 C8 4C 8B E1 0F 57 F6 0F 29 78 B8`

### DrawSmokeArray
- found · rva `0xD14250` · va `0x7FFB3E174250` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180CB4190(__int64 a1, __int64 a2, __int64 a3, __int64 a4, __int64 a5, unsigned int *a6)`
- needle: `48 89 54 24 10 55 41 54 48 8D AC 24`

### DrawSmokeVertex
- found · rva `0xD20600` · va `0x7FFB3E180600` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180C7B290(__int64 a1, __int64 a2, int a3, int a4, __int64 a5, __int64 a6)`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 41 56 41 57 48 83 EC ? 48 8B 9C 24 ? ? ? ? 4D 8B F8`

### DrawTeamIntro
- found · rva `0x76E5D0` · va `0x7FFB3DBCE5D0` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? ? ? ? ? 44 38 89`

### DrawViewPunch2
- found · rva `0x883420` · va `0x7FFB3DCE3420` · resolve `NONE` · extra `0x0`
- aliases: hkGetFOV.Create
- prototype: `float *__fastcall DrawViewPunch2(int a1, __int64 a2, __int64 a3, float *a4, float *a5, float *a6)`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 56 48 83 EC 40 49 8B E9 49 8B F8`

### dynamic_light_alloc
- found · rva `0x33F842C7` · va `0x7FFB713E42C7` · resolve `REL32_1` · extra `0x0`
- needle: `48 8B D9 45 33 C0 48 8B 0D ?? ?? ?? ?? BA 01 00 00 00 E8 ?? ?? ?? ?? 8B 0B`

### dynamic_light_manager
- found · rva `0x1599D8BF` · va `0x7FFB52DFD8BF` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 83 EC 28 48 8D 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? E8 ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05 ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05 ?? ?? ?? ?? 48 83 C4 28 C3 CC CC CC CC CC CC CC CC 48 83 EC 28 48 8D 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? E8 ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 C7 05 ?? ?? ?? ?? 00 00 00 00 48 89 05 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? 48 8B 05 ?? ?? ?? ?? 48 8D 15 ?? ?? ?? ?? 48 89 0D ?? ?? ?? ?? 48 83 C4 28 48 FF A0 ?? ?? ?? ?? CC CC CC CC CC CC CC CC CC 48 8B 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? E9 ?? ?? ?? ?? CC CC CC CC CC CC CC CC CC CC CC CC CC 48 8B`
- evidence: 14184: all rip disps masked + smart-grown n=1; needle starts at the lea rdx (fn 0xC9090+4,
- evidence: RIPREL_3 -> "CDynamicLightManager" str 0x1C43EA8, xref from 0xC9094 = game-system registrant).

### dynamic_light_time
- found · rva `0x760400` · va `0x7FFB3DBC0400` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 48 8B D9 85 D2 74 1A 48 8B 05 ?? ?? ?? ?? F3 0F 10 48 30`

### econ_item_view_invalidate_description
- found · rva `0x119A430` · va `0x7FFB3E5FA430` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ?? 48 89 74 24 ?? 57 48 83 EC 20 48 8D B9 ?? ?? ?? ?? 48 8B F1`

### econ_item_view_remove_attribute
- found · rva `0x119CB40` · va `0x7FFB3E5FCB40` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 48 63 81 ?? ?? ?? ?? 44 0F B7 CA`

### econ_item_view_set_attribute
- found · rva `0x119E900` · va `0x7FFB3E5FE900` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 48 8B D9 48 81 C1 08 02 00 00`

### EconItemViewInvalidateDescription
- found · rva `0x119A430` · va `0x7FFB3E5FA430` · resolve `NONE` · extra `0x0`
- aliases: econ_item_view_invalidate_description
- prototype: `void __fastcall sub_181102700(__int64 a1)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC 20 48 8D B9 ? ? ? ? 48 8B F1`

### EconItemViewRemoveAttribute
- found · rva `0x119CB40` · va `0x7FFB3E5FCB40` · resolve `NONE` · extra `0x0`
- aliases: econ_item_view_remove_attribute
- prototype: `void __fastcall sub_181104E80(__int64 a1, int a2)`
- needle: `40 53 48 83 EC 20 48 63 81 ? ? ? ? 44 0F B7 CA`

### EconItemViewSetAttribute
- found · rva `0x119E900` · va `0x7FFB3E5FE900` · resolve `NONE` · extra `0x0`
- aliases: econ_item_view_set_attribute
- prototype: `__int64 __fastcall sub_18111E1E0(__int64 a1)`
- needle: `40 53 48 83 EC 20 48 8B D9 48 81 C1 08 02 00 00 E8 ? ? ? ? 48 8B CB 48 83 C4 20 5B E9 ? ? ? ?`

### EmitPanoramaSound
- found · rva `0xC099E0` · va `0x7FFB3E0699E0` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 81 EC ? ? ? ? ? ? ? 48 8B 05`

### EmitSoundByHandle
- found · rva `0xC09790` · va `0x7FFB3E069790` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180B63B10(__int64 a1, int a2, int a3, __int64 a4)`
- needle: `40 53 48 83 EC 30 4C 89 4C 24 20 48 8B D9 45 8B C8 4C 8B C2 48 8B D1 48 8D 0D ?? ?? ?? ?? E8`

### entity_list
- found · rva `0x23B6260` · va `0x7FFB3F816260` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ?? ?? ?? ?? 8B FB C1 EB 0E`

### EquipItemInLoadout
- found · rva `0x83B740` · va `0x7FFB3DC9B740` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 89 54 24 ? 57 41 54 41 55 41 56 41 57 48 83 EC ? 0F B7 FA`

### ExecuteQueuedCreation
- found · rva `0x15B17E0` · va `0x7FFB3EA117E0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 81 EC 00 01 00 00 FF 81 48 0C 00 00 48 8D 44 24 28`

### find_hud_element
- found · rva `0x110BDAEE` · va `0x7FFB4E51DAEE` · resolve `REL32_1` · extra `0x0`
- needle: `48 89 5C 24 10 57 48 83 EC ? 48 8B 1D ? ? ? ? 48 8B F9 48 85 DB 0F 84 ? ? ? ? 48 8B 41 38 48 8D 0D ? ? ? ?`

### FindHudElement
- found · rva `0xE7C1E9` · va `0x7FFB3E2DC1E9` · resolve `NONE` · extra `0x0`
- prototype: `_QWORD **__fastcall sub_180DC1D50(__int64 a1, unsigned __int8 a2)`
- needle: `48 8D 15 ? ? ? ? 45 33 C0 B9 ? ? ? ? FF 15 ? ? ? ? EB ? 48 8B 15`

### FindHudElement
- found · rva `0xE7C1E9` · va `0x7FFB3E2DC1E9` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 48 8B 05 ? ? ? ? 48 8B D9 48 85 C0 74 ? 48 89 5C 24`

### FindSOCache
- found · rva `0x19B5A80` · va `0x7FFB3EE15A80` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18181F080(__int64 a1, int *a2, __int64 a3, __int64 a4)`
- needle: `48 89 5C 24 08 57 48 83 EC 30 4C 8B 52 08 48 8B D9 8B 0A`

### FireEventClientSide
- found · rva `0x9E30C0` · va `0x7FFB3DE430C0` · resolve `NONE` · extra `0x0`
- needle: `40 53 57 41 54 41 55 48 83 EC 38 48 8B 05 ? ? ? ? 45 0F B6 E8 48 8B FA 4C 8B E1 80 78 58 00 74 ? 48 8B 02 48 8B CA FF 50 08 48 8B D0 48 8D 0D ? ? ? ?`

### FirstPersonLegs
- found · rva `0x11D5A70` · va `0x7FFB3E635A70` · resolve `NONE` · extra `0x0`
- needle: `4C 8B DC 55 53 56 57 41 57 49 8D AB 78 FB FF FF 48 81 EC 60 05 00 00 8B 42 24 4D 8B F9 F2 0F 10 42 1C 49 8B F8 89 44 24`

### FlashOverlay
- found · rva `0x9F8650` · va `0x7FFB3DE58650` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180DAB2C0(__int64 a1, int a2)`
- needle: `40 55 41 55 41 57 48 8D 6C 24 ? 48 81 EC`
- evidence: Tightened: 2→1

### FollowEntity
- found · rva `0x218E80` · va `0x7FFB3D678E80` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 33 DB 48 8B F2 48 8B F9 45 84 C0 74 ?? 48 8B 41 10 4C 8B 00 4D 85 C0 74 ?? 48 8B 40 08 48 63 15 ?? ?? ?? ?? 48 8B 88 ?? ?? ?? ?? 0F B7 04 51 B9 FF FF 00 00 66 3B C1 74 ?? 4A 8B 0C 00 EB ?? 48 8B CB 48 8B 49 08 48 8B 01 FF 50 ?? 48 85 C0 74 ?? 48 39 98 ?? ?? ?? ?? 74 ?? BB E6 48 97 1C`

### FootIK_Clamp
- found · rva `0x82E650` · va `0x7FFB3DC8E650` · resolve `NONE` · extra `0x0`
- needle: `F3 0F 10 0A F3 0F 10 41 2C 0F 2F C1 76 05 F3 0F 11 49 2C F3 0F 10 02 0F 2F 41 38 76 05 F3 0F 11 41 38 F3 0F 10 4A 04 F3 0F 10 41 30 0F 2F C1 76 05 F3 0F 11 49 30 F3 0F 10 42 04 0F 2F 41 3C 76 05 F3 0F 11 41 3C F3 0F 10 4A 08 F3 0F 10 41 34 0F 2F C1 76 05 F3 0F 11 49 34 F3 0F 10 42 08 0F 2F 41 40 76 05 F3 0F 11 41 40 C3 CC CC CC CC CC 45`
- evidence: added 14183: clone disamb at 0x82CC10 (+81 ext incl pad)

### FootIK_SyncLocal
- found · rva `0x833140` · va `0x7FFB3DC93140` · resolve `NONE` · extra `0x0`
- needle: `48 89 54 24 10 55 53 56 57 41 54 41 57 48 8D AC 24 88 FB FF FF 48 81 EC 78 05 00 00 4C 8B F9 33 DB 8B CB 49 8B F0`
- evidence: FootIK_SyncLocal recovered (client.dll MD5 7BE7125C, build 14184): the published guard-template
- evidence: needle (`48 83 EC 28 8B 0D <rip> 65 48 8B 04 25 58 ...`) is shared by 455+ static-init-guard
- evidence: functions and its stale disps are unrecoverable; re-pinned per upstream lead to RVA 0x833140,
- evidence: the only function calling FootIK_Clamp (0x82E650, 8 call sites): it fetches the extended
- evidence: GetLocalController at entry and copies the foot-IK float block at [rsi+0x2C..0x40] — the same
- evidence: fields FootIK_Clamp clamps. Smart-grown n=1.

### ForceButtonsDown
- found · rva `0xA78780` · va `0x7FFB3DED8780` · resolve `NONE` · extra `0x0`
- needle: `40 57 41 56 48 83 EC 58 83 BA ?? ?? ?? ?? 03 48 8B FA`

### frame_stage_notify
- found · rva `0xB6DD00` · va `0x7FFB3DFCDD00` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 48 89 6C 24 20 57 48 83 EC 40 48 8B F9`
- evidence: restored 7291792 original needle (cd11a6e wrongly copied CLoopModeGame_OnPostDataUpdate's); n=1 @0xB6C330 fn start

### FrameStageNotify
- found · rva `0xB6DD00` · va `0x7FFB3DFCDD00` · resolve `NONE` · extra `0x0`
- aliases: frame_stage_notify
- needle: `48 89 5C 24 18 48 89 6C 24 20 57 48 83 EC 40 48 8B F9`

### FX_FireBullets
- found · rva `0xD239C0` · va `0x7FFB3E1839C0` · resolve `NONE` · extra `0x0`
- prototype: `void sub_180C7E380(unsigned int a1, __int64 a2, __int64 a3, __int64 *a4, __int64 a5, int a6, int a7, ...)`
- needle: `4C 89 4C 24 20 55 53 57 41 54 41 55 48 8D AC 24 80 FB FF FF 48 81 EC A0 05 00 00`

### game_entity_system
- found · rva `0x27151E8` · va `0x7FFB3FB751E8` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ?? ?? ?? ?? EB 02 8B C6`

### game_event_get_controller
- found · rva `0x1C2E5A0` · va `0x7FFB3F08E5A0` · resolve `RIPREL_3` · extra `0x80`
- aliases: GameEvent::GetPlayerController, game_event_get_pawn
- needle: `48 8D 05 ?? ?? ?? ?? 4D 8B F8 48 89 01`

### game_event_get_float
- found · rva `0xBA9700` · va `0x7FFB3E009700` · resolve `REL32_1` · extra `0x0`
- aliases: GameEvent::GetFloat
- needle: `E8 ?? ?? ?? ?? 0F 28 D8 89 5C 24 20`

### game_event_get_int
- found · rva `0xAF1110` · va `0x7FFB3DF51110` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 3D 00 80 00 00`

### game_event_get_pawn
- found · rva `0x1C2E5A8` · va `0x7FFB3F08E5A8` · resolve `RIPREL_3` · extra `0x88`
- aliases: game_event_get_controller
- needle: `48 8D 05 ? ? ? ? 4D 8B F8 48 89 01`

### game_event_get_string
- found · rva `0x965930` · va `0x7FFB3DDC5930` · resolve `REL32_1` · extra `0x0`
- aliases: GameEvent::GetString
- needle: `E8 ?? ?? ?? ?? 85 DB 0F 9F C3`

### game_event_manager
- found · rva `0x2222FA0` · va `0x7FFB3F682FA0` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ?? ?? ?? ?? 48 8B 01 FF 50 ?? FF C3`

### game_rules
- found · rva `0x255C8D8` · va `0x7FFB3F9BC8D8` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ?? ?? ?? ?? 4C 89 70 10`

### game_scene_node_set_mesh_group
- found · rva `0xAA1530` · va `0x7FFB3DF01530` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 8B 85 2C 85 01 00`

### game_scene_node_set_skeleton
- found · rva `0xAA0C40` · va `0x7FFB3DF00C40` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 40 84 ED 74 17`

### game_trace_manager
- found · rva `0x2223248` · va `0x7FFB3F683248` · resolve `RIPREL_3` · extra `0x0`
- aliases: GameTraceManager
- needle: `48 8B 0D ?? ?? ?? ?? 48 8D 34 52`

### GameEventManager_AddListener
- found · rva `0x9CA6E0` · va `0x7FFB3DE2A6E0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18097E030(__int64 a1, __int64 a2, const char *a3, unsigned __int8 a4)`
- needle: `48 89 5C 24 10 48 89 6C 24 18 56 57 41 56 48 83 EC ? 41 0F B6 E9 48 8D 99 ? ? ? ? 49 8B F0 4C 8B F2 48 8B F9`

### GameEventManager_UnserializeEvent
- found · rva `0xA1EB00` · va `0x7FFB3DE7EB00` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180992900(__int64 a1, __int64 a2)`
- needle: `48 8B C4 48 89 50 10 55 41 54 41 55 41 56 48 8D 68 D8 48 81 EC 08 01 00 00 48 89 58 D8 4C 8D B1`

### GameTraceLine
- found · rva `0xA1B040` · va `0x7FFB3DE7B040` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1809CDB30(int a1, int a2, int a3, int a4, __int64 a5, __int64 a6, __int64 a7)`
- needle: `4C 8B DC 49 89 5B 08 49 89 6B 10 49 89 73 18 57 48 81 EC ? ? ? ? 33 C0 0F 57 C0 66 0F 7F 44 24 ? 49 8B F8`

### GenerateDirectChallengeCode
- found · rva `0xF8F680` · va `0x7FFB3E3EF680` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? E8 ? ? ? ? 48 8B 05`

### get_aim_punch
- found · rva `0x853B80` · va `0x7FFB3DCB3B80` · resolve `REL32` · extra `0x0`
- aliases: GetAimPunch
- needle: `48 8D 54 24 20 E8 ? ? ? ? F3 0F 10 15 ? ? ? ? F3 0F 10 44 24 20 F3 0F 10 4C 24 28`

### get_bone_index
- found · rva `0x176F300` · va `0x7FFB3EBCF300` · resolve `NONE` · extra `0x0`
- needle: `44 8B 42 ?? 48 8B 12 E9`

### get_glow_color
- found · rva `0xBA98C0` · va `0x7FFB3E0098C0` · resolve `REL32_1` · extra `0x0`
- aliases: GlowManagerApplyGlow
- needle: `E8 ?? ?? ?? ?? F3 0F 10 BE ?? ?? ?? ?? 48 8B CF`

### get_inaccuracy
- found · rva `0x80DBE0` · va `0x7FFB3DC6DBE0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 55 56 57 48 81 EC B0 00 00 00`

### get_interp_amount
- found · rva `0x93FFA0` · va `0x7FFB3DD9FFA0` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 41 8B 96 68 03 00 00`

### get_interpolated_shoot_position
- found · rva `0x9043E0` · va `0x7FFB3DD643E0` · resolve `NONE` · extra `0x0`
- needle: `40 55 56 41 56 48 81 EC 20 01 00 00 48 8B 05 ? ? ? ? 49 8B F0 48 8B EA 4C 8B F1`

### get_invalid_hitbox
- found · rva `0x1775CC0` · va `0x7FFB3EBD5CC0` · resolve `NONE` · extra `0x0`
- needle: `40 55 41 55 41 57 48 83 EC 30 4C 8B 3D ? ? ? ?`

### get_player_interp
- found · rva `0x93FFA0` · va `0x7FFB3DD9FFA0` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 48 8B D9 48 8B 0D ? ? ? ? 48 83 C1 08`

### get_spread
- found · rva `0x7CF8B0` · va `0x7FFB3DC2F8B0` · resolve `NONE` · extra `0x0`
- aliases: GetSpread
- prototype: `__m128 __fastcall sub_1807CFBA0(__int64 a1)`
- needle: `48 63 91 00 1A 00 00 48 8B 81 88 03 00 00 85 D2 78 ? 48 83 FA 02 73 ? F3 0F 10 84 90 48 07 00 00 C3 F3 0F 10 80 48 07 00 00 C3 CC CC CC CC CC`

### get_tick_view_angles
- found · rva `0xD23910` · va `0x7FFB3E183910` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 81 EC F0 00 00 00 F3 0F 10 0A 48 8D 8C 24 10 01 00 00 41 8B D8 48 8B FA E8 ?? ?? ?? ?? F3 0F 10 4F 04`

### get_transforms_for_hitbox_list
- found · rva `0xAB1130` · va `0x7FFB3DF11130` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ?? 55 56 57 41 54 41 55 48 81 EC ?? ?? ?? ?? 49 63 30 4D 8B E0 48 8B EA 48 8B D9 85 F6`

### get_usercmd
- found · rva `0x944E50` · va `0x7FFB3DDA4E50` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 8B DA E8 ?? ?? ?? ?? 4C 8B C0`

### get_usercmd_base
- found · rva `0xFFFFFFFFE8BD0CC8` · va `0x7FFB26030CC8` · resolve `REL32_1` · extra `0x0`
- needle: `48 83 EC 28 E8 ?? ?? ?? ?? 8B 80 10 59 00 00`

### get_view_angles
- found · rva `0x73B75A7F` · va `0x7FFBB0FD5A7F` · resolve `REL32_1` · extra `0x0`
- needle: `8B 0D ?? ?? ?? ?? 8B D3 E8 ?? ?? ?? ?? F2 0F 10 00`

### get_viewmodel_offsets
- found · rva `0x8CF610` · va `0x7FFB3DD2F610` · resolve `NONE` · extra `0x0`
- needle: `40 55 53 56 41 56 41 57 48 8B EC 48 83 EC 20 4D`

### get_world_group_handle
- found · rva `0x3B9570` · va `0x7FFB3D819570` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 41 8B 5F 10`

### GetAbsOrigin
- found · rva `0x219310` · va `0x7FFB3D679310` · resolve `RIPREL` · extra `0x0`
- needle: `F8 ? 75 ? E8 ? ? ? ? F3`

### GetAnimLayers
- found · rva `0x930AA0` · va `0x7FFB3DD90AA0` · resolve `NONE` · extra `0x0`
- needle: `40 53 56 57 48 83 EC 50 33 F6 48 8B F9 41 83 F8 02 0F 85`
- evidence: added 14183: n=1 @0x92F100

### GetAttributeDefByName
- found · rva `0x112A240` · va `0x7FFB3E58A240` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 57 41 56 41 57 48 83 EC 60 48 8D 05`

### GetBaseEntity
- found · rva `0x9F7310` · va `0x7FFB3DE57310` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180967600(__int64 a1, int a2)`
- needle: `4C 8D 49 ? 81 FA`

### GetBombsiteACenter
- found · rva `0x8CD630` · va `0x7FFB3DD2D630` · resolve `RIPREL` · extra `0x0`
- needle: `54 24 ? E8 ? ? ? ? EB 0A`

### GetBombsiteBCenter
- found · rva `0x8CD690` · va `0x7FFB3DD2D690` · resolve `RIPREL` · extra `0x0`
- needle: `EB 0A 48 8D 54 24 ? E8 ? ? ? ? F2`

### GetBonePosition
- found · rva `0x15DEB85` · va `0x7FFB3EA3EB85` · resolve `NONE` · extra `0x0`
- needle: `48 89 6C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 41 56 48 83 EC ? 4D 8B F1 49 8B E8`
- evidence: --- ported from blegacyatt/src/sdk/valve/signatures/signatures.cpp ---

### GetBonePositionByName
- found · rva `0x9532F0` · va `0x7FFB3DDB32F0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1808C81E0(__int64 a1, __int64 a2)`
- needle: `40 53 48 83 EC ? 48 8B 89 ? ? ? ? 48 8B DA 48 8B 01 FF 50 ? 48 8B C8`

### GetBonePositionInPanelSpace
- found · rva `0xE3E140` · va `0x7FFB3E29E140` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? F3 0F 10 0D 6C 0A E9 00 48 8B F1 0F`

### GetChatObject
- found · rva `0x11A5AE0` · va `0x7FFB3E605AE0` · resolve `REL32_1` · extra `0x0`
- aliases: get_chat_object
- prototype: `__int64 sub_1810C3670()`
- needle: `E8 ? ? ? ? 48 8B E8 48 85 C0 0F 84 ? ? ? ? 4C 8D 05`

### GetClientSystem
- found · rva `0x11113E0` · va `0x7FFB3E5713E0` · resolve `NONE` · extra `0x0`
- needle: `48 8D 05 ? ? ? ? C3 CC CC CC CC CC CC CC CC 48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 30 48 8B FA`

### GetCommandContext
- found · rva `0x917450` · va `0x7FFB3DD77450` · resolve `NONE` · extra `0x0`
- needle: `40 55 41 56 48 83 EC 68 4C 8B F2 83 F9 06 0F 87 16 03 00 00 48 63 C1 48 8D 15`

### GetConfirmedMatchPlayerCount
- found · rva `0xF93D70` · va `0x7FFB3E3F3D70` · resolve `NONE` · extra `0x0`
- needle: `48 8B 05 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? 48 85 C0 48 0F 45 C8 48 83 C1 18 E9 ?? ?? ?? ??`

### GetControllerCmd
- found · rva `0x944E50` · va `0x7FFB3DDA4E50` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1808BDC00(__int64 a1, int a2)`
- needle: `40 53 48 83 EC 20 8B DA E8 ? ? ? ? 4C`

### GetCooldownReason
- found · rva `0xF93D90` · va `0x7FFB3E3F3D90` · resolve `NONE` · extra `0x0`
- needle: `8B 05 ? ? ? ? 48 8D 15 ? ? ? ? FF C8`

### GetCooldownSecondsRemaining
- found · rva `0xF93F00` · va `0x7FFB3E3F3F00` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? A8 ? 74 ? 48 8D 4C 24`

### GetCooldownType
- found · rva `0xF93F70` · va `0x7FFB3E3F3F70` · resolve `NONE` · extra `0x0`
- needle: `8B 15 ? ? ? ? 8D 42 ? 83 F8`

### GetCurrentDisplayMode
- found · rva `0xF942F0` · va `0x7FFB3E3F42F0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall GetCurrentDisplayMode(__int64 a1, __int64 *out)`
- needle: `40 55 56 48 8D 6C 24 ? 48 81 EC ? ? ? ? 48 8B 0D`

### GetCUserCmdArray
- found · rva `0x945070` · va `0x7FFB3DDA5070` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180901320(__int64 a1, int a2)`
- needle: `48 89 4C 24 ? 41 56 41 57`

### GetCUserCmdBySequenceNumber
- found · rva `0x944E50` · va `0x7FFB3DDA4E50` · resolve `NONE` · extra `0x0`
- aliases: get_usercmd
- prototype: `__int64 __fastcall sub_180901120(__int64 a1, int a2)`
- needle: `40 53 48 83 EC ? 8B DA E8 ? ? ? ? 4C 8B C0`

### GetCUserCmdTick
- found · rva `0x15DC1A0` · va `0x7FFB3EA3C1A0` · resolve `NONE` · extra `0x0`
- prototype: `int *__fastcall sub_18150F540(__int64 a1, int *a2)`
- needle: `48 83 EC ? 4C 8B 0D ? ? ? ? 4C 8B DA`

### GetDirectChallengeCode
- found · rva `0xF96350` · va `0x7FFB3E3F6350` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? F7 05`

### GetDirectChallengeCodeForClan
- found · rva `0xF963A0` · va `0x7FFB3E3F63A0` · resolve `NONE` · extra `0x0`
- needle: `48 81 EC ? ? ? ? 85 D2`

### GetEconItemSystem
- found · rva `0x1199400` · va `0x7FFB3E5F9400` · resolve `NONE` · extra `0x0`
- aliases: item_system
- prototype: `__int64 sub_180379830()", // Tightened: 11→1`
- needle: `48 83 EC 28 48 8B 05 ?? ?? ?? ?? 48 85 C0 0F 85 81`

### GetEntityByIndex
- found · rva `0x9F7310` · va `0x7FFB3DE57310` · resolve `NONE` · extra `0x0`
- aliases: GetBaseEntity
- needle: `4C 8D 49 10 81 FA FE 7F 00 00 77 47 8B CA C1 F9`
- evidence: canonical long sig (external signatures.cpp, n=1 @0x9F5970); short `4C 8D 49 ? 81 FA` kept by GetBaseEntity

### GetEntityByIndex
- found · rva `0x9F7310` · va `0x7FFB3DE57310` · resolve `NONE` · extra `0x0`
- aliases: GetBaseEntity
- needle: `4C 8D 49 10 81 FA FE 7F 00 00 77 47 8B CA C1 F9`
- evidence: same canonical long sig as row1 (external); dedup+scan prove single GetEntityByIndex target @0x9F5970 -> alias row

### GetEntityHandle
- found · rva `0x9DDFF0` · va `0x7FFB3DE3DFF0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18094E8D0(__int64 a1)`
- needle: `48 85 C9 74 32 48 8B 49 10 48 85 C9 74 29 44 8B 41 10 BA`

### GetEntityIndexFromController
- found · rva `0x15DC1A0` · va `0x7FFB3EA3C1A0` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ? ? ? ? 8B 8D ? ? ? ? 8D 51`

### GetGameModeName
- found · rva `0xF99990` · va `0x7FFB3E3F9990` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? 48 8B 0D ? ? ? ? ? ? ? FF 90 ? ? ? ? 48 85 C0 74 ? 48 8B 0D ? ? ? ? ? ? ? 4C 8B 42`

### GetGraphicsDriverInfo
- found · rva `0xF99D90` · va `0x7FFB3E3F9D90` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall GetGraphicsDriverInfo(__int64 a1, __int64 *out)`
- needle: `48 89 5C 24 ? 55 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 ? ? ? ? 48 81 EC ? ? ? ? 4C 8B E2 48 8D 4D`

### GetHitGroup
- found · rva `0xAAE4F0` · va `0x7FFB3DF0E4F0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180A17C40(__int64 a1)`
- needle: `40 53 48 83 EC 20 48 83 79 10 00 48 8B D9 74 16 E8 ?? ?? ?? ?? 84 C0 75 0D 48 8B 43 10 8B 40 38`

### GetHostSteamId
- found · rva `0xF9A530` · va `0x7FFB3E3FA530` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 48 8B 0D ?? ?? ?? ?? 48 8B 01 FF 50 78 48 8B 0D ?? ?? ?? ?? 48 8B D8 48 8B 11 FF 52 78 48 85 C0 74 33`

### GetInaccuracy
- found · rva `0x80DBE0` · va `0x7FFB3DC6DBE0` · resolve `NONE` · extra `0x0`
- aliases: get_inaccuracy
- needle: `48 89 5C 24 ? 55 56 57 48 81 EC ? ? ? ? 44 0F 29 84 24`

### GetInventoryManager
- found · rva `0x83FD60` · va `0x7FFB3DC9FD60` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 *sub_1808008F0()`
- needle: `E8 ? ? ? ? 48 8B D3 48 8B C8 4C 8B 00 41 FF 90 10 02 00 00 48 8B 0D ? ? ? ? 48 85 C9`

### GetItemViewByID
- found · rva `0x112D3A0` · va `0x7FFB3E58D3A0` · resolve `NONE` · extra `0x0`
- prototype: `uintptr_t __fastcall GetItemViewByID(uintptr_t, uint64_t)`
- needle: `48 89 54 24 ? 53 48 83 EC ? 48 8B D9 48 85 D2 75 ? 33 C0 48 83 C4 ? 5B C3 48 83 C1 38 48 8D`

### GetLocalController
- found · rva `0x96B260` · va `0x7FFB3DDCB260` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 28 83 F9 FF 75 17 48 8B 0D ?? ?? ?? ?? 48 8D 54 24 30 48 8B 01 FF 90 10 03 00 00 8B 08 48 63 C1 48 8D 0D ?? ?? ?? ?? 48 8B 04 C1 48 83 C4 28 C3 CC CC CC CC CC CC CC CC CC CC CC CC CC 48 83 EC 28 83`
- evidence: 14184: rip disps masked + pad-grown n=1 @0x96B260 (simple variant: published tail
- evidence: `lea rcx; mov rax,[rcx+rax*8]` only fits this one, not the extended twin at 0x96B2A0).

### GetLocalControllerById
- found · rva `0x96B2A0` · va `0x7FFB3DDCB2A0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1808E1070(int a1)`
- needle: `48 83 EC 28 83 F9 FF 75 ? 48 8B 0D ? ? ? ? 48 8D 54 24 ? 48 8B 01 FF 90 ? ? ? ? 8B 08 48 63 C1 4C 8D 05`

### GetLocalPawn
- found · rva `0x96B2A0` · va `0x7FFB3DDCB2A0` · resolve `NONE` · extra `0x0`
- aliases: get_aim_punch
- prototype: `__int64 __fastcall sub_1808E1070(int a1)`
- needle: `48 83 EC ? 83 F9 ? 75 ? 48 8B 0D ? ? ? ? 48 8D 54 24 ? ? ? ? FF 90 ? ? ? ? ? ? 48 63 C1 4C 8D 05`

### GetMapBspName
- found · rva `0x9B4A00` · va `0x7FFB3DE14A00` · resolve `NONE` · extra `0x0`
- needle: `48 8B 0D ?? ?? ?? ?? 48 8B 01 48 FF A0 70 01 00 00`

### GetMapBspName
- found · rva `0x9B4A00` · va `0x7FFB3DE14A00` · resolve `NONE` · extra `0x0`
- needle: `48 8B 0D ? ? ? ? ? ? ? 48 FF A0 ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? 48 89 5C 24 ? 57 48 83 EC ? 41 8B D8`

### GetMapName
- found · rva `0xFA4980` · va `0x7FFB3E404980` · resolve `NONE` · extra `0x0`
- prototype: `__int64 sub_180EDD4F0()`
- needle: `48 83 EC ? 48 8B 0D ? ? ? ? ? ? ? FF 90 ? ? ? ? 48 8B C8 48 83 C4`

### GetMapsInCurrentMapGroup
- found · rva `0xFA4AB0` · va `0x7FFB3E404AB0` · resolve `NONE` · extra `0x0`
- needle: `33 D2 E9 ? ? ? ? ? ? ? ? ? ? ? ? ? 40 53 55`

### GetMapWaitTimeInSeconds
- found · rva `0xFA49A0` · va `0x7FFB3E4049A0` · resolve `NONE` · extra `0x0`
- prototype: `int __fastcall GetMapWaitTimeInSeconds(__int64 a1, const char *map, const char *mode)`
- needle: `48 83 EC ? 49 8B C0 4C 8B D2 48 85 D2 74 ? 48 85 C0 74 ? 48 8D 4C 24 ? 41 B0 ? 48 89 4C 24 ? 4C 8D 4C 24 ? 49 8B CA 48 8B D0 E8 ? ? ? ? 84 C0 74 ? 8B 54 24 ? 4C 8D 4C 24 ? 8B 4C 24 ? 4C 8D 44 24 ? E8 ? ? ? ? 8B 44 24 ? 48 83 C4 ? C3 33 C0 48 83 C4 ? C3 ? ? ? ? 83 3D ? ? ? ? 00`

### GetMatchmakingStatusString
- found · rva `0xFA7A10` · va `0x7FFB3E407A10` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 8B 15 ?? ?? ?? ?? 48 8B D9 65 48 8B 04 25 58 00 00 00 B9 68 00 00 00 48 8B 04 D0 8B 04 01 39 05 ?? ?? ?? ?? 7F 38`

### GetMatrixForView
- found · rva `0x160B60` · va `0x7FFB3D5C0B60` · resolve `NONE` · extra `0x0`
- prototype: `double __fastcall sub_180169C50(__int64 a1, __int64 a2, __int64 a3)`
- needle: `40 53 48 83 EC 60 0F 29 74 24 50 0F 57 DB F3 0F 10 ? ? ? ? ? 49 8B D8`

### GetPanelAttrStringSetter
- found · rva `0x17B1530` · va `0x7FFB3EC11530` · resolve `NONE` · extra `0x0`
- needle: `4C 8B DC 49 89 5B 08 49 89 6B 10 49 89 73 18 57 48 83 EC 60 49 C7 43 C0 8D 09 00 00 48 8D 05 ? ? ? ? 49 89 43 B8`

### GetPlayerAssists
- found · rva `0xFAA710` · va `0x7FFB3E40A710` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B CA FF 15 ?? ?? ?? ?? 48 8B 1D ?? ?? ?? ?? 33 C9 48 8B F0 33 FF 8B 5B 10 0F 1F 80 00 00 00 00 3B CB 74 33 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 8B 88 F4 03 00 00 C1 E9 08 F6 C1 01 74 05 48 63 C7 EB 08 48 8B C8 E8 ?? ?? ?? ?? 48 3B C6 74 0C 8D 4F 01 8B F9 EB C9 BF FF FF FF FF 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 48 8B 88 28 08 00 00 48 8B 5C 24 30 48 8B 74 24 38 48 83 C4 20 5F E9 ?? ?? ?? ?? 48 8B 5C 24 30 B8 FF FF FF FF 48 8B 74 24 38 48 83 C4 20 5F C3 CC CC CC CC CC CC CC CC 48 89 5C 24 08 48 89 6C`

### GetPlayerDeaths
- found · rva `0xFAB980` · va `0x7FFB3E40B980` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B CA FF 15 ?? ?? ?? ?? 48 8B 1D ?? ?? ?? ?? 33 C9 48 8B F0 33 FF 8B 5B 10 0F 1F 80 00 00 00 00 3B CB 74 33 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 8B 88 F4 03 00 00 C1 E9 08 F6 C1 01 74 05 48 63 C7 EB 08 48 8B C8 E8 ?? ?? ?? ?? 48 3B C6 74 0C 8D 4F 01 8B F9 EB C9 BF FF FF FF FF 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 48 8B 88 28 08 00 00 48 8B 5C 24 30 48 8B 74 24 38 48 83 C4 20 5F E9 ?? ?? ?? ?? 48 8B 5C 24 30 B8 FF FF FF FF 48 8B 74 24 38 48 83 C4 20 5F C3 CC CC CC CC CC CC CC CC 48 83`

### GetPlayerInterp
- found · rva `0x93FFA0` · va `0x7FFB3DD9FFA0` · resolve `NONE` · extra `0x0`
- aliases: get_player_interp
- prototype: `float __fastcall sub_1808B9460(__int64 a1)`
- needle: `40 53 48 83 EC ? 48 8B D9 48 8B 0D ? ? ? ? 48 83 C1`

### GetPlayerKills
- found · rva `0xFABB10` · va `0x7FFB3E40BB10` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B CA FF 15 ?? ?? ?? ?? 48 8B 1D ?? ?? ?? ?? 33 C9 48 8B F0 33 FF 8B 5B 10 0F 1F 80 00 00 00 00 3B CB 74 33 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 8B 88 F4 03 00 00 C1 E9 08 F6 C1 01 74 05 48 63 C7 EB 08 48 8B C8 E8 ?? ?? ?? ?? 48 3B C6 74 0C 8D 4F 01 8B F9 EB C9 BF FF FF FF FF 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 48 8B 88 28 08 00 00 48 8B 5C 24 30 48 8B 74 24 38 48 83 C4 20 5F E9 ?? ?? ?? ?? 48 8B 5C 24 30 B8 FF FF FF FF 48 8B 74 24 38 48 83 C4 20 5F C3 CC CC CC CC CC CC CC CC 40`

### GetPlayerModel
- found · rva `0xFABD30` · va `0x7FFB3E40BD30` · resolve `NONE` · extra `0x0`
- prototype: `char *__fastcall sub_180F1AF20(__int64 a1, __int64 a2)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D ? ? ? ? 33 C9 48 8B F0 33 FF 8B 5B ? 0F 1F 80 ? ? ? ? 3B CB 74 ? 8B CF E8 ? ? ? ? 48 85 C0 74 ? 8B 88 ? ? ? ? C1 E9 ? F6 C1 ? 74 ? 48 63 C7 EB ? 48 8B C8 E8 ? ? ? ? 48 3B C6 74 ? 8D 4F ? 8B F9 EB ? BF ? ? ? ? 8B CF E8 ? ? ? ? 48 8B D8 48 85 C0 74 ? 48 8B C8 E8 ? ? ? ? 48 85 C0 48 0F 45 D8 48 8B CB E8 ? ? ? ? 0F B7 D8 E8 ? ? ? ? 8B D3 45 33 C0 48 8B C8 E8 ? ? ? ? 48 8B D8`

### GetPlayerMoney
- found · rva `0xFABF20` · va `0x7FFB3E40BF20` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 ? 0F 84 ? ? ? ? 48 83 3D ? ? ? ? 00 0F 84 ? ? ? ? 48 89 74 24 ? 48 8B CB 48 89 7C 24 ? FF 15 ? ? ? ? 48 8B 3D ? ? ? ? 33 C9`

### GetPlayerMVPs
- found · rva `0xFABC80` · va `0x7FFB3E40BC80` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B CA FF 15 ?? ?? ?? ?? 48 8B 1D ?? ?? ?? ?? 33 C9 48 8B F0 33 FF 8B 5B 10 0F 1F 80 00 00 00 00 3B CB 74 33 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 8B 88 F4 03 00 00 C1 E9 08 F6 C1 01 74 05 48 63 C7 EB 08 48 8B C8 E8 ?? ?? ?? ?? 48 3B C6 74 0C 8D 4F 01 8B F9 EB C9 BF FF FF FF FF 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 17 48 8B C8 48 8B 5C 24 30 48 8B 74 24 38 48 83 C4 20 5F E9 ?? ?? ?? ?? 48 8B 5C 24 30 B8 FF FF FF FF 48 8B 74 24 38 48 83 C4 20 5F C3 CC CC CC CC CC CC CC CC CC CC CC CC 48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B CA FF 15 40`

### GetPlayerPing
- found · rva `0xFAC230` · va `0x7FFB3E40C230` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B CA FF 15 ?? ?? ?? ?? 48 8B 1D ?? ?? ?? ?? 33 C9 48 8B F0 33 FF 8B 5B 10 0F 1F 80 00 00 00 00 3B CB 74 33 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 8B 88 F4 03 00 00 C1 E9 08 F6 C1 01 74 05 48 63 C7 EB 08 48 8B C8 E8 ?? ?? ?? ?? 48 3B C6 74 0C 8D 4F 01 8B F9 EB C9 BF FF FF FF FF 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 17 48 8B C8 48 8B 5C 24 30 48 8B 74 24 38 48 83 C4 20 5F E9 ?? ?? ?? ?? 48 8B 5C 24 30 B8 FF FF FF FF 48 8B 74 24 38 48 83 C4 20 5F C3 CC CC CC CC CC CC CC CC CC CC CC CC 48 89 5C 24 08 48 89 6C`

### GetPlayerPremierRankStatsObject
- found · rva `0xFAC2E0` · va `0x7FFB3E40C2E0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? ? ? ? 48 8B DA 48 8B 7F`

### GetPlayerRoundKills
- found · rva `0xFAC4C0` · va `0x7FFB3E40C4C0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B CA FF 15 ?? ?? ?? ?? 48 8B 1D ?? ?? ?? ?? 33 C9 48 8B F0 33 FF 8B 5B 10 0F 1F 80 00 00 00 00 3B CB 74 33 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 8B 88 F4 03 00 00 C1 E9 08 F6 C1 01 74 05 48 63 C7 EB 08 48 8B C8 E8 ?? ?? ?? ?? 48 3B C6 74 0C 8D 4F 01 8B F9 EB C9 BF FF FF FF FF 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 48 8B 88 28 08 00 00 48 8B 5C 24 30 48 8B 74 24 38 48 83 C4 20 5F E9 ?? ?? ?? ?? 48 8B 5C 24 30 B8 FF FF FF FF 48 8B 74 24 38 48 83 C4 20 5F C3 CC CC CC CC CC CC CC CC 48 89 5C 24 08 48 89 74`

### GetPlayersInQueueForMap
- found · rva `0xFAE6A0` · va `0x7FFB3E40E6A0` · resolve `NONE` · extra `0x0`
- prototype: `int __fastcall GetPlayersInQueueForMap(__int64 a1, const char *map, const char *mode)`
- needle: `48 83 EC ? 49 8B C0 4C 8B D2 48 85 D2 74 ? 48 85 C0 74 ? 48 8D 4C 24 ? 41 B0 ? 48 89 4C 24 ? 4C 8D 4C 24 ? 49 8B CA 48 8B D0 E8 ? ? ? ? 84 C0 74 ? 8B 54 24 ? 4C 8D 4C 24 ? 8B 4C 24 ? 4C 8D 44 24 ? E8 ? ? ? ? 8B 44 24 ? 48 83 C4 ? C3 33 C0 48 83 C4 ? C3 ? ? ? ? 48 89 5C 24`

### GetPlayerStatus
- found · rva `0xFADDF0` · va `0x7FFB3E40DDF0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 41 54 41 55 41 56 41 57 48 83 EC ? 4C 8B E2`

### GetPlayerTeamName
- found · rva `0xFAE2B0` · va `0x7FFB3E40E2B0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA 48 8B EA`

### GetPlayerVoiceVolume
- found · rva `0xFAE440` · va `0x7FFB3E40E440` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 48 8B 05 ? ? ? ? ? ? ? 48 8B 99`

### GetPositionInPanelSpace
- found · rva `0xE3F170` · va `0x7FFB3E29F170` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 89 58 ? 57 48 81 EC ? ? ? ? F3 0F 10 84 24`

### GetReachableDataCenters
- found · rva `0xFB1A80` · va `0x7FFB3E411A80` · resolve `NONE` · extra `0x0`
- needle: `48 89 54 24 10 53 55 56 57 41 54 41 57 48 81 EC 68 02 00 00 48 8B F9 48 8B F2 B9 1C 00 00 00 FF 15 ?? ?? ?? ?? 48 85 C0`

### GetRemovedAimpunch
- found · rva `0x177E942` · va `0x7FFB3EBDE942` · resolve `NONE` · extra `0x0`
- prototype: `__int64 sub_18010E740()`
- needle: `0F B7 84 24 98 00 00 00 B9 FF FF 00 00 66 3B C1 75 49 B8 FF FF FF FF 66 3B C1 75 3F 33 C9 FF 15 ?? ?? ?? ??`

### GetRemovedAimPunch_E8
- found · rva `0x8CD430` · va `0x7FFB3DD2D430` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_18084D6E0(__int64 a1, __int64 a2)`
- needle: `E8 ? ? ? ? 4C 8B C0 48 8D 55 ? 48 8B CB E8 ? ? ? ? 48 8D 0D`

### GetRotatingOfficialMapGroupCurrentState
- found · rva `0xFB24E0` · va `0x7FFB3E4124E0` · resolve `NONE` · extra `0x0`
- needle: `48 81 EC ? ? ? ? 48 8B CA 48 8D 15`

### GetServerName
- found · rva `0xFB3520` · va `0x7FFB3E413520` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 48 8B D9 48 8B 0D ? ? ? ? 48 85 C9 74 ? E8 ? ? ? ? 48 85 C0`

### GetSessionSettings
- found · rva `0xFD1AE0` · va `0x7FFB3E431AE0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ?? 55 48 8B EC 48 83 EC 30 48 8D 05 ?? 46 FB FF`

### GetSettingInfo
- found · rva `0xFB39C0` · va `0x7FFB3E4139C0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall GetSettingInfo(__int64 a1, int *out)`
- needle: `40 55 56 57 41 54 41 55 41 56 41 57 48 81 EC ? ? ? ? 48 8D 6C 24 ? 83 7A ? 00`

### GetSettingString
- found · rva `0xFB3FE0` · va `0x7FFB3E413FE0` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 48 8D 4C 24 30 E8 ? ? ? ? 48 8B 54 24 40 48 8D 44 24 48 48 85 D2 48 0F 45 C2 48 8B 40 08 48 85 C0`

### GetSoCache
- found · rva `0x19B5A80` · va `0x7FFB3EE15A80` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 4C 8B 52`

### GetSpawnGroup
- found · rva `0x15B44D0` · va `0x7FFB3EA144D0` · resolve `REL32` · extra `0x0`
- needle: `48 8B 0D ?? ?? ?? ?? 48 85 C9 74 0E E8 ?? ?? ?? ?? 48 8B 0D`

### GetSurfaceData
- found · rva `0x9E3D40` · va `0x7FFB3DE43D40` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_180953540(__int64 a1)`
- needle: `E8 ? ? ? ? 80 78 18 00`

### GetTickBase
- found · rva `0x944C50` · va `0x7FFB3DDA4C50` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_1808BDA00(__int64 a1)`
- needle: `E8 ? ? ? ? EB ? 48 8B 05 ? ? ? ? 8B 40`

### GetTimeSpentMatchmaking
- found · rva `0xFA78D0` · va `0x7FFB3E4078D0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B F9 48 8B F2 B9 1C 00 00 00 FF 15 ?? ?? ?? ??`

### GetTournamentStageCount
- found · rva `0xFB7BC0` · va `0x7FFB3E417BC0` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D ? ? ? ? 48 85 C0 48 0F 45 C8 8B 41 ? ? ? A8 ? 74 ? 48 8B 49 ? 48 83 E1 ? 48 83 79 ? ? 76 ? ? ? ? ? ? 74 ? FF 15 ? ? ? ? 85 C0 0F 44 1D ? ? ? ? 8B C3 48 83 C4 ? 5B C3 40 53`

### GetTournamentStageNameByIndex
- found · rva `0xFB7C20` · va `0x7FFB3E417C20` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? 49 63 D8 A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D ? ? ? ? 48 85 C0 48 0F 45 C8 8B 41 ? ? ? A8 ? 74 ? 48 8B 49 ? 48 83 E1 ? 48 83 79 ? ? 76 ? ? ? ? ? ? 00 74 ? FF 15 ? ? ? ? 85 C0 75 ? 85 DB 78 ? 3B 1D ? ? ? ? 7D ? 48 8B 05 ? ? ? ? 48 8B 54 D8 ? 8B 42 ? C1 E8 ? A8 ? 74 ? 48 8B 42 ? 48 83 E0 ? 48 83 78 ? ? 76 ? ? ? ? 48 83 C4 ? 5B C3 48 8D 05 ? ? ? ? 48 83 C4 ? 5B C3 ? ? ? ? 40 53`

### GetTournamentTeamCount
- found · rva `0xFB7CC0` · va `0x7FFB3E417CC0` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D ? ? ? ? 48 85 C0 48 0F 45 C8 8B 41 ? ? ? A8 ? 74 ? 48 8B 49 ? 48 83 E1 ? 48 83 79 ? ? 76 ? ? ? ? ? ? 74 ? FF 15 ? ? ? ? 85 C0 0F 44 1D ? ? ? ? 8B C3 48 83 C4 ? 5B C3 48 89 5C 24`

### GetTournamentTeamFlagByID
- found · rva `0xFB7D20` · va `0x7FFB3E417D20` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? 41 8B F8 A8 ? 0F 84 ? ? ? ? 48 8B 05 ? ? ? ? 48 8D 0D ? ? ? ? 48 85 C0 48 0F 45 C8 8B 41 ? ? ? A8 ? 74 ? 48 8B 49 ? 48 83 E1 ? 48 83 79 ? ? 76 ? ? ? ? ? ? 74 ? FF 15 ? ? ? ? 85 C0 75 ? 48 63 05 ? ? ? ? 85 C0 7E ? 4C 8B 15 ? ? ? ? 4C 8B C8 48 8B CB 49 8D 52 ? 66 0F 1F 44 00 ? ? ? ? 41 8B 40 ? ? ? A8`

### GetTournamentTeamFlagById
- found · rva `0xFB7D20` · va `0x7FFB3E417D20` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 05 41 8B F8 A8 01 0F 84 81 00 00 00 48 8B 05 ? ? ? ? 48`

### GetTournamentTeamFlagByIndex
- found · rva `0xFB7E00` · va `0x7FFB3E417E00` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? 49 63 D8 A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D ? ? ? ? 48 85 C0 48 0F 45 C8 8B 41 ? ? ? A8 ? 74 ? 48 8B 49 ? 48 83 E1 ? 48 83 79 ? ? 76 ? ? ? ? ? ? 00 74 ? FF 15 ? ? ? ? 85 C0 75 ? 85 DB 78 ? 3B 1D ? ? ? ? 7D ? 48 8B 05 ? ? ? ? 48 8B 54 D8 ? 8B 42 ? ? ? A8`

### GetTournamentTeamNameByID
- found · rva `0xFB7EA0` · va `0x7FFB3E417EA0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? 41 8B F8 A8 ? 0F 84 ? ? ? ? 48 8B 05 ? ? ? ? 48 8D 0D ? ? ? ? 48 85 C0 48 0F 45 C8 8B 41 ? ? ? A8 ? 74 ? 48 8B 49 ? 48 83 E1 ? 48 83 79 ? ? 76 ? ? ? ? ? ? 74 ? FF 15 ? ? ? ? 85 C0 75 ? 48 63 05 ? ? ? ? 85 C0 7E ? 4C 8B 15 ? ? ? ? 4C 8B C8 48 8B CB 49 8D 52 ? 66 0F 1F 44 00 ? ? ? ? 41 8B 40 ? C1 E8`

### GetTournamentTeamNameById
- found · rva `0xFB7EA0` · va `0x7FFB3E417EA0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 05 41 8B F8 A8 01 0F 84 82 00 00 00 48 8B 05 ? ? ? ? 48`

### GetTournamentTeamNameByIndex
- found · rva `0xFB7F80` · va `0x7FFB3E417F80` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? 49 63 D8 A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D ? ? ? ? 48 85 C0 48 0F 45 C8 8B 41 ? ? ? A8 ? 74 ? 48 8B 49 ? 48 83 E1 ? 48 83 79 ? ? 76 ? ? ? ? ? ? 00 74 ? FF 15 ? ? ? ? 85 C0 75 ? 85 DB 78 ? 3B 1D ? ? ? ? 7D ? 48 8B 05 ? ? ? ? 48 8B 54 D8 ? 8B 42 ? C1 E8 ? A8 ? 74 ? 48 8B 42 ? 48 83 E0 ? 48 83 78 ? ? 76 ? ? ? ? 48 83 C4 ? 5B C3 48 8D 05 ? ? ? ? 48 83 C4 ? 5B C3 ? ? ? ? 48 89 5C 24`

### GetTournamentTeamTagByID
- found · rva `0xFB8020` · va `0x7FFB3E418020` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? 41 8B F8 A8 ? 74`

### GetTournamentTeamTagByIndex
- found · rva `0xFB80F0` · va `0x7FFB3E4180F0` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? 49 63 D8 A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D ? ? ? ? 48 85 C0 48 0F 45 C8 8B 41 ? ? ? A8 ? 74 ? 48 8B 49 ? 48 83 E1 ? 48 83 79 ? ? 76 ? ? ? ? ? ? 00 74 ? FF 15 ? ? ? ? 85 C0 75 ? 85 DB 78 ? 3B 1D ? ? ? ? 7D ? 48 8B 05 ? ? ? ? 48 8B 44 D8`

### GetTraceInfo
- found · rva `0x886250` · va `0x7FFB3DCE6250` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 81 EC ? ? ? ? 48 8B E9 0F 29 74 24`

### GetTraceInfo_v2
- found · rva `0x886250` · va `0x7FFB3DCE6250` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180844F90(__int64 a1, __int64 a2, float a3, unsigned __int64 *a4)`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 81 EC ? ? ? ? 48 8B E9 0F 29 74 24`

### GetUserCmdManager
- found · rva `0x944EE0` · va `0x7FFB3DDA4EE0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1808BDC90(__int64 a1)`
- needle: `41 56 41 57 48 83 EC ? 48 8D 54 24`

### GetViewAngles
- found · rva `0xB71600` · va `0x7FFB3DFD1600` · resolve `NONE` · extra `0x0`
- aliases: get_view_angles, oGetViewAngles
- prototype: `__int64 *__fastcall sub_180AD5CA0(__int64 a1, int a2)`
- needle: `4C 8B C1 85 D2 74 08 48 8D 05 ? ? ? ? C3`

### GetViewAngles
- found · rva `0xB71600` · va `0x7FFB3DFD1600` · resolve `NONE` · extra `0x0`
- aliases: get_view_angles, oGetViewAngles
- needle: `8B 0D ? ? ? ? 8B D3 E8 ? ? ? ? F2 0F 10 00`
- evidence: --- New patterns added per user request ---
- evidence: CLIENT.DLL
- evidence: 2nd GetViewAngles site from owner's external signatures.cpp (3rd distinct site vs row1's 4C 8B C1 getter); n=1 @0xB0639D

### GetViewModelOffsets
- found · rva `0xD0F3E0` · va `0x7FFB3E16F3E0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_18084EE40(__int64 viewmodel, float *outOffsets, float *outFov)`
- needle: `40 53 48 83 EC 60 48 8B 41 08 49 8B D8 8B 48 30 48 C1 E9 0C F6 C1 01 0F 85 48 01 00 00 41 B8 07 00 00 00`

### GetWeaponInAccuracyRecoveryTime
- found · rva `0x80E930` · va `0x7FFB3DC6E930` · resolve `REL32_1` · extra `0x0`
- prototype: `__m128 __fastcall sub_180796600(__int64 a1)`
- needle: `E8 ? ? ? ? F3 0F 10 B7 ? ? ? ? F3 0F 5E F8`

### GetWorldFovResolver
- found · rva `0x88B040` · va `0x7FFB3DCEB040` · resolve `NONE` · extra `0x0`
- prototype: `float __fastcall sub_18080CEF0(__int64 a1)`
- needle: `40 53 48 83 EC 50 48 8B D9 E8 ? ? ? ? 48 85 C0 74 ? 48 8B C8 48 83 C4 50 5B E9`

### global_vars
- found · rva `0x222BF88` · va `0x7FFB3F68BF88` · resolve `RIPREL_3` · extra `0x0`
- aliases: GlobalVars_ptr, GlobalVars, I::GlobalVars
- needle: `48 8B 05 ?? ?? ?? ?? 44 8B 40 44`

### GlobalLightUpdateState
- found · rva `0xB23F10` · va `0x7FFB3DF83F10` · resolve `NONE` · extra `0x0`
- aliases: thirdperson_update
- prototype: `_BYTE *__fastcall sub_180A8B5A0(__int64 a1)`
- needle: `4C 8B DC 57 48 81 EC C0 00 00 00 48`

### GloveApply_PerTick
- found · rva `0xC659D0` · va `0x7FFB3E0C59D0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180BFBBD0(__int64 a1)`
- needle: `40 55 56 57 48 8D AC 24 ? ? ? ? 48 81 EC ? ? ? ? 48 8B B9 B0 00 00 00 48 8B F1 48 85 FF`

### GlowManagerShouldGlow
- found · rva `0xBAB290` · va `0x7FFB3E00B290` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ? ? ? ? 45 33 F6 84 C0 0F 84`

### GlowObjectManager_GetInstance
- found · rva `0xBA99D0` · va `0x7FFB3E0099D0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 sub_180B0ACD0()`
- needle: `48 8B 05 ? ? ? ? C3 CC CC CC CC CC CC CC CC 8B 41 38 C3`

### handle_view_angles
- found · rva `0x1C9AAC0` · va `0x7FFB3F0FAAC0` · resolve `RIPREL_7` · extra `0x40`
- needle: `FF FF FF FF 48 8D 05 ?? ?? ?? ?? 48 89 0D ?? ?? ?? ??`
- evidence: Tightened: added prologue to disambiguate 61→1 match

### HandleBulletPenetration
- found · rva `0x8A2230` · va `0x7FFB3DD02230` · resolve `NONE` · extra `0x0`
- aliases: handle_bullet_penetration, oHandleBulletPenetration
- needle: `48 8B C4 44 89 48 ? 48 89 50 ? 48 89 48 ? 55 57`

### HandleBulletPenetration_v2
- found · rva `0x8A2230` · va `0x7FFB3DD02230` · resolve `NONE` · extra `0x0`
- aliases: handle_bullet_penetration, oHandleBulletPenetration
- needle: `48 8B C4 44 89 48 ? 48 89 50 ? 48 89 48 ? 55 57`

### HandleEntityList
- found · rva `0x768DEE87` · va `0x7FFBB3D3EE87` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_1801C3700(__int64 a1, __int64 a2, __int64 a3, __int64 a4, __int64 a5, int a6, int a7)`
- needle: `8B 02 39 01 75 ? 48 8B 42 10`

### HandleTeamIntro
- found · rva `0x76E5D0` · va `0x7FFB3DBCE5D0` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? ? ? ? ? 44 38 89`

### HasOngoingMatch
- found · rva `0xFB9A10` · va `0x7FFB3E419A10` · resolve `NONE` · extra `0x0`
- needle: `0F B6 05 ? ? ? ? 24 01`
- evidence: Tightened: 2→1

### history_field_alloc
- found · rva `0x7B3BF0` · va `0x7FFB3DC13BF0` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 48 8B D0 48 8D 4E 28`

### hud
- found · rva `0x25D0968` · va `0x7FFB3FA30968` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 05 ?? ?? ?? ?? 48 85 C0 74 71`

### hud_death_notice_clear
- found · rva `0x48F15C29` · va `0x7FFB86375C29` · resolve `REL32_1` · extra `0x0`
- needle: `85 C0 75 09 48 8D 4E E0 E8 ?? ?? ?? ?? 48 8B 5C 24 40`

### hud_weapon_selection_update
- found · rva `0xFFFFFFFFC44A657A` · va `0x7FFB0190657A` · resolve `REL32_1` · extra `0x0`
- needle: `49 8B E3 5F C3 48 8B CB E8 ?? ?? ?? ?? 48 8B CB E8 ?? ?? ?? ??`

### HudChatPrintf
- found · rva `0x11A3540` · va `0x7FFB3E603540` · resolve `REL32_1` · extra `0x0`
- aliases: hud_chat_printf
- prototype: `__int64 sub_1810C10F0(__int64 a1, unsigned int a2, __int64 a3, ...)`
- needle: `E8 ? ? ? ? 49 8B 4E 20 BA ? ? ? ?`

### IGameEvent_GetInt64
- found · rva `0xAF1110` · va `0x7FFB3DF51110` · resolve `NONE` · extra `0x0`
- aliases: GameEvent_GetInt64
- prototype: `__int64 __fastcall sub_180A96140(__int64 a1, _BYTE *a2, unsigned int a3)`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B 01 41 8B F0`

### IGameEvent_GetName
- found · rva `0x9E8630` · va `0x7FFB3DE48630` · resolve `NONE` · extra `0x0`
- aliases: GameEvent::GetName
- prototype: `char *__fastcall sub_18099BE30(__int64 a1)`
- needle: `8B 41 14 0F BA E0 1E 73 05 48 8D 41 18 C3`

### IGameEvent_GetPlayerController
- found · rva `0x9E8A40` · va `0x7FFB3DE48A40` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18099C120(__int64 a1, __int64 a2)`
- needle: `48 83 EC 38 8B 02 4C 8D 44 24 20`

### IGameEvent_GetString
- found · rva `0x9E9D30` · va `0x7FFB3DE49D30` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18099D3B0(__int64 a1, __int64 a2, __int64 a3)`
- needle: `48 83 EC 38 8B 02 48 83 C1 58 89 44 24 20 8B 42 04 89 44 24 24 48 8B 42 08 48 8D 54 24 20 48 89 44 24 28 E8 ? ? ? ? 48 83 C4 38 C3 CC CC CC 33 C9`

### IGameEvent_SetString
- found · rva `0xA13FB0` · va `0x7FFB3DE73FB0` · resolve `NONE` · extra `0x0`
- aliases: GameEvent::SetString
- prototype: `__int64 __fastcall sub_1809C6E90(__int64 a1, __int64 a2, __int64 a3, __int64 a4)`
- needle: `48 83 EC 38 8B 02 48 83 C1 58 89 44 24 20 41 B1 1A`

### InfoForResourceTypeCCompositeMaterial_TypeManager
- found · rva `0x14E52A0` · va `0x7FFB3E9452A0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1813D9600(int a1, __int64 a2)`
- needle: `40 55 41 56 48 83 EC 68 48 8B EA 83 F9 06 0F 87 B4 02 00 00`

### init_particle_path_buffer
- found · rva `0x1978EE0` · va `0x7FFB3EDD8EE0` · resolve `NONE` · extra `0x0`
- aliases: init_particle_path_buffer_alt
- needle: `48 89 5C 24 ?? 57 48 83 EC ?? 8B 41 ?? 48 8D 79`

### init_particle_path_buffer_alt
- found · rva `0x1978EE0` · va `0x7FFB3EDD8EE0` · resolve `NONE` · extra `0x0`
- aliases: init_particle_path_buffer
- needle: `48 89 5C 24 ? 57 48 83 EC ? 8B 41 ? 48 8D 79`

### InitFilter
- found · rva `0x3521B0` · va `0x7FFB3D7B21B0` · resolve `NONE` · extra `0x0`
- aliases: TraceInitFilter2
- prototype: `__int64 __fastcall sub_18032BBF0(__int64 a1, _DWORD *a2, __int64 a3, char a4, char a5)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 0F B6 41 ? 33 FF 24 C9 C7 41 ?`

### InitPlayerMovementTraceFilter
- found · rva `0x8BE170` · va `0x7FFB3DD1E170` · resolve `NONE` · extra `0x0`
- aliases: InitPlayerMovementTraceFilter2, oTraceInit
- prototype: `__int64 __fastcall sub_180840660(__int64 a1, _DWORD *a2, __int64 a3, char a4)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 0F B6 41 ? 33 FF C7 41 ?`

### InitTraceData
- found · rva `0x87F820` · va `0x7FFB3DCDF820` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8D 79 ? 33 F6 C7 47`

### InitTraceInfo
- found · rva `0x1775CC0` · va `0x7FFB3EBD5CC0` · resolve `NONE` · extra `0x0`
- aliases: oInitTraceInfo
- needle: `40 55 41 55 41 57 48 83 EC`
- evidence: --- cspatterns.dev additions (verified 07/06/2026) -----------------------
- evidence: PopupEventHandle removed: alias of PanoramaEvent (same address, identical needle).

### InsecureEmitter
- found · rva `0xCF09A0` · va `0x7FFB3E1509A0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 20 56 48 83 EC 20 48 8B D9 48 89 6C 24 30 48 8B E9 48 8B 0D ? ? ? ? 48 8B 01`

### InsertSubtickMoveStep
- found · rva `0xA6F160` · va `0x7FFB3DECF160` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 58 0F 57 C0 4C 8B C1 0F 2E C8 7A 06 0F 84 ?? ?? ?? ?? 0F 2E 0D ?? ?? ?? ??`
- evidence: Appendix batch (client.dll, build 14185): movement/prediction tick functions located by IDA
- evidence: decompile evidence (2026-09-10 appendix addresses shifted; found by semantics, not the table).
- evidence: n=1 @0xA6F160

### InterpolateShootPosition
- found · rva `0x9043E0` · va `0x7FFB3DD643E0` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ? ? ? ? 41 8B 86 ? ? ? ? C1 E8 ? A8 ? 0F 85`
- evidence: --- ported from blegacyatt signatures.cpp (2026-09 state), validated n=1 on build 14186 before commit ---

### inventory_destroy
- found · rva `0x1A51CA5` · va `0x7FFB3EEB1CA5` · resolve `NONE` · extra `0x0`
- needle: `85 D2 0F 88 ?? ?? ?? ?? 48 89 5C 24`

### inventory_update_weapon_rows
- found · rva `0xEA8650` · va `0x7FFB3E308650` · resolve `NONE` · extra `0x0`
- needle: `4C 8B DC 55 57 48 83 EC ? 48 63 41`

### is_glowing
- found · rva `0xFFFFFFFF8BFF04D8` · va `0x7FFAC94504D8` · resolve `REL32_1` · extra `0x0`
- needle: `48 8B EA 48 8B F9 E8 ?? ?? ?? ?? 45 33 F6 84 C0`

### IsDemoOrHltv
- found · rva `0xFCBB90` · va `0x7FFB3E42BB90` · resolve `NONE` · extra `0x0`
- prototype: `char sub_180EFE9B0()`
- needle: `48 83 EC ? 48 8B 0D ? ? ? ? ? ? ? FF 90 ? ? ? ? 84 C0 75 ? 38 05`

### IsFakePlayer
- found · rva `0xFCBD10` · va `0x7FFB3E42BD10` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 ? 0F 84 ? ? ? ? 48 83 3D ? ? ? ? 00 0F 84 ? ? ? ? 48 89 74 24 ? 48 8B CB 48 89 7C 24 ? FF 15 ? ? ? ? 48 8B 3D ? ? ? ? 33 DB`

### IsLatched
- found · rva `0xFCC450` · va `0x7FFB3E42C450` · resolve `NONE` · extra `0x0`
- needle: `0F B6 81 ? ? ? ? C3 ? ? ? ? ? ? ? ? 48 83 EC ? 33 C9`

### IsLocalPlayerWatchingOwnDemo
- found · rva `0xFCC5C0` · va `0x7FFB3E42C5C0` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180F3AFE0()`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC 20 48 8B 0D ? ? ? ? 48 8B 01`

### IsOverwatch
- found · rva `0xFCC7F0` · va `0x7FFB3E42C7F0` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 28 E8 ? ? ? ? 0F B6 40 72 48 83 C4`

### IsPartyMember
- found · rva `0xFCC810` · va `0x7FFB3E42C810` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC 20 48 85 D2 74 69 48 8B CA FF 15 ?? ?? ?? ?? 48 8B 0D ?? ?? ?? ?? 48 8B F8 48 8B 11 FF 52 78`

### IsPlayerAlive
- found · rva `0xFCC940` · va `0x7FFB3E42C940` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B CA FF 15 ?? ?? ?? ?? 48 8B 1D ?? ?? ?? ?? 33 C9 48 8B F0 33 FF 8B 5B 10 0F 1F 80 00 00 00 00 3B CB 74 33 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 8B 88 F4 03 00 00 C1 E9 08 F6 C1 01 74 05 48 63 C7 EB 08 48 8B C8 E8 ?? ?? ?? ?? 48 3B C6 74 0C 8D 4F 01 8B F9 EB C9 BF FF FF FF FF 8B CF E8 ?? ?? ?? ?? 48 8B C8`

### IsPlayerConnected
- found · rva `0xFCC9E0` · va `0x7FFB3E42C9E0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B CA FF 15 ?? ?? ?? ?? 48 8B 1D ?? ?? ?? ?? 33 C9 48 8B F0 33 FF 8B 5B 10 0F 1F 80 00 00 00 00 3B CB 74 33 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 1B 8B 88 F4 03 00 00 C1 E9 08 F6 C1 01 74 05 48 63 C7 EB 08 48 8B C8 E8 ?? ?? ?? ?? 48 3B C6 74 0C 8D 4F 01 8B F9 EB C9 BF FF FF FF FF 8B CF E8 ?? ?? ?? ?? 48 85 C0 74 3E`

### IsSessionActive
- found · rva `0xFCD3E0` · va `0x7FFB3E42D3E0` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? 48 8B 0D ? ? ? ? ? ? ? FF 50 ? 48 85 C0 0F 95 C0 48 83 C4 ? C3 CC CC CC CC 48 89 5C 24 18 48 89 74 24 20 41 56`

### item_system
- found · rva `0x1199400` · va `0x7FFB3E5F9400` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 28 48 8B 05 ? ? ? ? 48 85 C0 0F 85 81`

### KickPlayer
- found · rva `0xFEF300` · va `0x7FFB3E44F300` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 48 8B DA 48 8D 15 ?? ?? ?? ?? 48 8B CB FF 15 ?? ?? ?? ?? 85 C0 75 14 BA 02 00`

### KillFeedbackEmitter
- found · rva `0x8C9290` · va `0x7FFB3DD29290` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18084B0F0(__int64 a1, __int64 a2)`
- needle: `48 89 5C 24 08 48 89 74 24 18 48 89 7C 24 20 55 41 56 41 57 48 8B EC 48 81 EC 80 00 00 00 44 8B`

### knife_swing_or_stab
- found · rva `0x834800` · va `0x7FFB3DC94800` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 28 BA 01 00 00 00 E8 ? ? ? ? 33 C0 48 83 C4 28 C3`

### Kv3Ctor
- found · rva `0x15C4630` · va `0x7FFB3EA24630` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC 20 33 FF 48 8B D9 48 89 79 28 48 89 79 30 44 88 41 25`

### Kv3Dtor
- found · rva `0x15C4720` · va `0x7FFB3EA24720` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57 48 83 EC 20 48 8B 79 08 48 8B D9 48 85 FF 74 27`

### Kv3Find
- found · rva `0x15C5900` · va `0x7FFB3EA25900` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 38 8B 02 45 33 C0 89 44 24 20 8B 42 04 89 44 24 24 48 8B 42 08 48 8D 54 24 20 48 89 44 24 28 E8 ?? ?? ?? ?? 48 83 C4 38 C3`

### Kv3SetString
- found · rva `0x15C6810` · va `0x7FFB3EA26810` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 56 48 83 EC 20 48 83 39 00 49 8B F0 48 8B EA 48 8B D9`

### LandingBoundaryInjector
- found · rva `0x8E57B0` · va `0x7FFB3DD457B0` · resolve `NONE` · extra `0x0`
- needle: `40 55 53 56 57 48 8B EC 48 83 EC ?? 8B 9A D4 00 00 00 48 8B F2 48 8B F9`
- evidence: n=1 @0x8E57B0: 3x InsertSubtickMoveStep (0xA6F160) at landed.frac (gated m<1), landed+hW, landed+1tick

### LandingRecordWriter
- found · rva `0x8DE8C0` · va `0x7FFB3DD3E8C0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 55 56 57 48 81 EC ?? ?? ?? ?? F3 0F 10 82 D0 00 00 00`
- evidence: n=1 @0x8DE8C0: contact quadratic (discriminant+sqrt in-fn), writes landed tick/frac + CMovementVelocityQuantizer_t landed vel xyz; called from 0x8C3840 (ProcessMovement landing path)

### LaunchTrainingMap
- found · rva `0xCF0B70` · va `0x7FFB3E150B70` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC 40 45 33 C0 48 8D 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? FF 15 ?? ?? ?? ??`

### LaunchWarmupMap
- found · rva `0x13980` · va `0x7FFB3D473980` · resolve `NONE` · extra `0x0`
- needle: `E9 2C FF FF FF CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC`

### level_initialization
- found · rva `0x1C65368` · va `0x7FFB3F0C5368` · resolve `RIPREL_3` · extra `0xB8`
- needle: `48 8D 05 ?? ?? ?? ?? C6 41 10 00`

### level_shutdown
- found · rva `0x9E3D90` · va `0x7FFB3DE43D90` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 30 80 B9 0E 13 00 00 00 48 8B D9 0F 84 ? ? ? ? 48 8B 05 ? ? ? ? F3 0F 10`

### LevelInit
- found · rva `0x95A310` · va `0x7FFB3DDBA310` · resolve `NONE` · extra `0x0`
- aliases: hkLevelInit.Create
- prototype: `__int64 __fastcall sub_1808D0100(__int64 a1)`
- needle: `40 55 56 41 56 48 8D 6C 24 ? 48 81 EC ? ? ? ? 48`

### LevelInit
- found · rva `0x95A310` · va `0x7FFB3DDBA310` · resolve `NONE` · extra `0x0`
- aliases: hkLevelInit.Create
- needle: `48 89 74 24 ? 57 48 83 EC ? 48 8B 0D ? ? ? ? 48 8B FA`

### LevelShutdown
- found · rva `0xB98DB0` · va `0x7FFB3DFF8DB0` · resolve `NONE` · extra `0x0`
- aliases: hkLevelShutdown.Create, level_shutdown
- needle: `48 83 EC 28 48 8B 0D ? ? ? ? 48 8D 15 ? ? ? ? 45 33 C9 45 33 C0 48 8B 01 FF 50 30 48 85 C0 74 11 48 8B 0D ? ? ? ? 48 8B D0 4C 8B 01 41 FF 50 40 48 83 C4 28 E9`

### LevelShutdown
- found · rva `0xB98DB0` · va `0x7FFB3DFF8DB0` · resolve `NONE` · extra `0x0`
- aliases: hkLevelShutdown.Create, level_shutdown
- needle: `48 83 EC ? 48 8B 0D ? ? ? ? 48 8D 15 ? ? ? ? 45 33 C9 45 33 C0 ? ? ? FF 50 ? 48 85 C0 74 ? 48 8B 0D ? ? ? ? 48 8B D0 ? ? ? 41 FF 50 ? 48 83 C4`

### local_player_controller
- found · rva `0x2537628` · va `0x7FFB3F997628` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 39 1D ?? ?? ?? ?? 75 04 B0 01`

### LookupBone
- found · rva `0x9532F0` · va `0x7FFB3DDB32F0` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_1808C81E0(__int64 a1, __int64 a2)`
- needle: `E8 ? ? ? ? 48 8B 8D ? ? ? ? B3`

### ManageGlowSceneObject
- found · rva `0xB78680` · va `0x7FFB3DFD8680` · resolve `RIPREL` · extra `0x0`
- aliases: ManageGlowSceneObjectPointer
- needle: `E8 ? ? ? ? 48 8B 4F ? 0F 28 7C`

### MarkInterpLatchFlagsDirty
- found · rva `0x224F50` · va `0x7FFB3D684F50` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180218070(__int64 a1, unsigned int a2)`
- needle: `40 53 56 57 48 83 EC ? 80 3D ? ? ? ? 00`

### MatchFoundHandler
- found · rva `0xD00D20` · va `0x7FFB3E160D20` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall MatchFoundHandler(__int64 thisptr, __int64 *kv)`
- needle: `48 85 D2 0F 84 ? ? ? ? 48 8B C4 55 53 56 57 48 8D A8`

### material_manager
- found · rva `0x2797870` · va `0x7FFB3FBF7870` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ?? ?? ?? ?? 80 A5 E7 00 00 00 EF`

### ModernSubtickJumpCheck
- found · rva `0xA660F0` · va `0x7FFB3DEC60F0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 53 56 48 81 EC 58 01 00 00`

### ModulationUpdate
- found · rva `0xA71D20` · va `0x7FFB3DED1D20` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1809DA450(__int64 a1, char a2)`
- needle: `48 89 5C 24 08 57 48 83 EC 20 8B FA 48 8B D9 E8 ? ? ? ? 84 C0 0F 84`

### MouseInputEnabled
- found · rva `0xCFCB90` · va `0x7FFB3E15CB90` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 80 B9 ?? ?? ?? ?? ?? 48 8B D9 75 78`

### MovementServices_ctor
- found · rva `0x8BD830` · va `0x7FFB3DD1D830` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57 48 83 EC 20 48 8B D9 E8 ? ? ? ? 33 ED 48 8D 05 ? ? ? ? 48 89 03`
- evidence: added 14183: n=1 @0x8BBDF0

### MovementServices_RunCommand
- found · rva `0xA72E70` · va `0x7FFB3DED2E70` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 81 EC C8 00 00 00 48 89 58 10 48 89`

### NetUpdatePreStart
- found · rva `0xBE6460` · va `0x7FFB3E046460` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall CPrediction::NetUpdatePreStart(...)`
- needle: `40 53 57 41 54 41 55 41 57 48 83 EC 70 48 8D 05 ?? ?? ?? ?? 48 C7 44 24 28 4E 02 00 00`
- evidence: n=1 @0xBE6460; strings "NetUpdatePreStart", "CPrediction::NetUpdatePreStart"

### NoClipOnChange
- found · rva `0x15D6D0` · va `0x7FFB3D5BD6D0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1801643B0(__int64 a1)`
- needle: `40 53 55 56 57 48 83 EC 48 80 B9 00 06 00 00 00`

### NoSpread1
- found · rva `0xD23910` · va `0x7FFB3E183910` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 81 EC F0 00`
- evidence: No-spread helper used by the cs2-internal no-spread feature (sibling of GetInaccuracy/CalcSpread).

### OnAddEntity
- found · rva `0x9F83B0` · va `0x7FFB3DE583B0` · resolve `NONE` · extra `0x0`
- needle: `48 89 74 24 10 57 48 83 EC 20 41 B9 FF 7F 00 00 41 8B C0 41 23 C1 48 8B F2 41 83 F8 FF 48 8B F9 44 0F 45 C8 41 81 F9 00 40 00 00 73 0D FF 81 20`

### OnRemoveEntity
- found · rva `0x15DD1F0` · va `0x7FFB3EA3D1F0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 40 48 8B D9 C6 05 ?? ?? ?? ?? 01 48 8B 49 28 48 85 C9 74 08 48 8B D3 E8 ?? ?? ?? ?? 4C 8B 43 18 33 F6 4D 85 C0 74 61 48 8B 0D ?? ?? ?? ?? 48 8D 15 ??`

### OverrideView
- found · rva `0xD03090` · va `0x7FFB3E163090` · resolve `NONE` · extra `0x0`
- needle: `40 53 57 48 83 EC ? 48 8B FA E8 ? ? ? ? 48 8B 05 ? ? ? ? 80 78 58 00 0F 84`

### PanoramaEvent
- found · rva `0xD571A0` · va `0x7FFB3E1B71A0` · resolve `NONE` · extra `0x0`
- needle: `40 56 57 41 57 48 83 EC ? 48 8B 3D ? ? ? ? 4D 85 C0`

### particle_create_effect
- found · rva `0x7CB410` · va `0x7FFB3DC2B410` · resolve `NONE` · extra `0x0`
- needle: `4C 8B DC 53 48 81 EC 90 00 00 00 F2 0F 10 05`

### particle_destroy_effect
- found · rva `0x9D69C0` · va `0x7FFB3DE369C0` · resolve `NONE` · extra `0x0`
- needle: `83 FA FF 0F 84 ?? ?? ?? ?? 41 54`

### particle_manager
- found · rva `0x22233E8` · va `0x7FFB3F6833E8` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 35 ?? ?? ?? ?? 44 89 6C 24 ??`

### particle_set_control_point
- found · rva `0xA125F0` · va `0x7FFB3DE725F0` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 58 F3 41 0F 10 51 04 F3 41 0F 10 09 F3 41 0F 10 59 08`

### particle_set_entity_binding
- found · rva `0xA126C0` · va `0x7FFB3DE726C0` · resolve `NONE` · extra `0x0`
- needle: `41 54 41 55 41 57 48 81 EC 90 00 00 00 4D 8B F9`

### particle_set_transform
- found · rva `0xA12BE0` · va `0x7FFB3DE72BE0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ?? 48 89 6C 24 ?? 48 89 74 24 ?? 57 48 83 EC 40 48 8B F9 49 8B E9`

### ParticleCollection
- found · rva `0x202130` · va `0x7FFB3D662130` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1801F4D90(__int64 a1)`
- needle: `48 89 5C 24 08 57 48 83 EC 20 0F 28 05 ? ? ? ? 48 8B D9 0F 11 01`

### ParticleManagerGetter
- found · rva `0x9E3E90` · va `0x7FFB3DE43E90` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ? ? ? ? 4C 8B A6 ? ? ? ? 4C 8B F8 48 85 C0 0F 85`
- evidence: === NEW PATTERNS FROM EXTERNAL SOURCE (verified n=1 on build 14182) ===

### pClientMode
- found · rva `0x2573910` · va `0x7FFB3F9D3910` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8D 0D ? ? ? ? 48 69 C0 ? ? ? ? 48 03 C1 C3 CC CC`

### pCSGOInput
- found · rva `0x2238450` · va `0x7FFB3F698450` · resolve `RIPREL_3` · extra `0x0`
- aliases: CSGOInput_ptr, Input, csgo_input
- needle: `48 8B 0D ? ? ? ? 4C 8B C6 8B 10 E8`

### pCvar
- found · rva `0x2797618` · va `0x7FFB3FBF7618` · resolve `RIPREL` · extra `0x0`
- needle: `48 83 EC ? ? 8B ? ? ? ? ? 48 8D 54 ? ? 4C`

### pEntityList
- found · rva `0x27151E8` · va `0x7FFB3FB751E8` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 89 0D ? ? ? ? E9 ? ? ? ? CC`

### pEntitySystem
- found · rva `0x25464D0` · va `0x7FFB3F9A64D0` · resolve `RIPREL` · extra `0x0`
- aliases: EntitySystem
- needle: `48 89 ? ? ? ? ? 4C 63 ? ? ? ? ? 44 3B ? ? ? ? ? 0F`

### pGameEntitySystem
- found · rva `0x27151E8` · va `0x7FFB3FB751E8` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 1D ? ? ? ? 48 89 1D ? ? ? ?`

### pGameEventManager
- found · rva `0x2797720` · va `0x7FFB3FBF7720` · resolve `RIPREL` · extra `0x0`
- needle: `48 8B 0D ?? ?? ?? ?? 48 8D 15 ?? ?? ?? ?? 41 B8 0D 00 00 00 48 8B 01 FF 50`
- evidence: g_pGameEventManager (CGameEventManager*). Anchors the Game Events dumper.
- evidence: This CreateEvent-call idiom recurs at every fire site; all matches load
- evidence: the SAME global, so first-match riprel resolution is correct.
- evidence: Tightened: added suffix bytes to disambiguate 50→1 match

### pGameRules
- found · rva `0x255C8D8` · va `0x7FFB3F9BC8D8` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 1D ? ? ? ? 48 8D 54 24 ? 0F 28 D0 48 8D 4C 24 ?`

### pGameTraceManager
- found · rva `0x2223248` · va `0x7FFB3F683248` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ? ? ? ? 48 8B D0 C7 44 24 ? 04 00 00 00 48 C7 44 24 ? 01 30 1C 00`

### pGetBBox
- found · rva `0x255C8D8` · va `0x7FFB3F9BC8D8` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ? ? ? ? 48 85 C9 74 ? ? ? ? 48 FF A0 ? ? ? ? 48 8D 05`

### pGlobalVariables
- found · rva `0x222BF88` · va `0x7FFB3F68BF88` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 89 15 ? ? ? ? 48 89 42`

### pGlowManager
- found · rva `0x255C8F0` · va `0x7FFB3F9BC8F0` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 05 ? ? ? ? C3 CC CC CC CC CC CC CC CC 8B 41`

### pHudPanel
- found · rva `0x25D0968` · va `0x7FFB3FA30968` · resolve `RIPREL` · extra `0x0`
- needle: `48 89 35 ? ? ? ? E8 ? ? ? ? 48 85`

### PhysicsRunThink_Controller
- found · rva `0x9615B0` · va `0x7FFB3DDC15B0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall PhysicsRunThink_Controller(__int64 a1)`
- needle: `48 89 5C 24 20 57 48 81 EC D0 06 00 00 48 8B 01`

### PhysicsRunThink_Ctrl
- found · rva `0x9615B0` · va `0x7FFB3DDC15B0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1808D7310(__int64 a1)`
- needle: `48 89 5C 24 ? 57 48 81 EC ? ? ? ? ? ? ? 48 8B F9 FF 90`

### PhysicsRunThink_Pawn
- found · rva `0xBAE0A0` · va `0x7FFB3E00E0A0` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180B0ED50(__int64 a1)`
- needle: `48 89 5C 24 ?? 48 89 74 24 ?? 57 48 83 EC ?? 8B 81 ?? ?? ?? ?? 48 8B F9 C1 E8 19 A8 01 75`
- evidence: Tightened: 2→1

### pixelsurf_assist
- found · rva `0xC14D90` · va `0x7FFB3E074D90` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 56 57 41 56 48 81 EC ? ? ? ? 4C 8B F1 48 8D 94 24 D0 00 00 00 48 8B 0D ? ? ? ? 48 8B 01 FF 90 10 03 00 00`
- evidence: added 14183: external sig, n=1 @0xC133C0 (view.cpp screen-pixel/aspect + view-proj matrix fn, reads this+0x440/0x448)

### planted_c4
- found · rva `0x24C9290` · va `0x7FFB3F929290` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 1D ?? ?? ?? ?? 48 8B D3 4C 8B 81`

### player_validator
- found · rva `0xBB0A00` · va `0x7FFB3E010A00` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 41 56 41 57 48 83 EC 20 44 8B 89 30 05 00 00`

### PlayParticleEffect
- found · rva `0xA3D850` · va `0x7FFB3DE9D850` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 7C 24 ? 55 41 56 41 57 48 8D 6C 24 ? 48 81 EC ? ? ? ? 48 8B D9`

### PlayVSound_client
- found · rva `0x1621530` · va `0x7FFB3EA81530` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18150ED00(__int64 a1)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 55 48 8D 6C 24 ? 48 81 EC ? ? ? ? 33 FF`

### pLocalPlayerController
- found · rva `0x2537628` · va `0x7FFB3F997628` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 05 ? ? ? ? 41 89 BE`

### pMainMenuPanel
- found · rva `0xBFC442` · va `0x7FFB3E05C442` · resolve `NONE` · extra `0x0`
- needle: `EC 28 48 8B 05 ?? ?? ?? ?? 48 8D 15 ?? ?? ?? ?? 48 8B 48 08 48 8B 01 FF 90 78 01 00 00`

### PointerToGetSpreadFunction
- found · rva `0x7CF8B0` · va `0x7FFB3DC2F8B0` · resolve `NONE` · extra `0x0`
- needle: `48 63 91 00 1A 00 00 48 8B 81 88 03 00 00 85 D2 78 10 48 83 FA 02 73 0A F3 0F 10 84 90 48 07 00 00 C3 F3 0F 10 80 48 07 00 00 C3 CC CC CC CC CC`
- evidence: added 14183: n=1 @0x7CE9D0 +748 spread leaf (old framed wrapper gone in 14183)

### PooGetEntityList
- found · rva `0x4F240` · va `0x7FFB3D4AF240` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 28 48 8D 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? FF 15 ?? ?? ?? ?? 48 8B 05 ?? ?? ?? ?? 48 8D 15 ?? ?? ?? ?? 48 89 05 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 C7 05 ?? ?? ?? ?? 00 00 00 00 48 89 05 ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05 ?? ?? ?? ?? B8 FF FF 00 00 66 89 05 ?? ?? ?? ?? FF 15 ?? ?? ?? ?? 48 8B 05 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? 48 89 05 ?? ?? ?? ?? 48 8D 05 ?? ?? ?? ?? 48 89 05 ?? ?? ?? ?? 48 83 C4 28 E9 ?? ?? ?? ?? CC CC CC CC CC CC CC 48 8D 15`
- evidence: 14184: stale lea-disp byte (9E) masked + smart-grown n=1 @0x4F240. Template is a family of
- evidence: 14 identical CRT dynamic-init twins (published needle structure preserved); twin identity vs
- evidence: 14183 is not recoverable from the single stale byte, first-in-code twin kept.

### post_network_data_received
- found · rva `0xB0A950` · va `0x7FFB3DF6A950` · resolve `NONE` · extra `0x0`
- needle: `48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 56 48 83 EC 40 48 83 B9 A0 05 00 00 00 4D 8B F1`

### PostNetworkDataReceived
- found · rva `0xBE8EE0` · va `0x7FFB3E048EE0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall CPrediction::PostNetworkDataReceived(...)`
- needle: `48 89 5C 24 10 48 89 4C 24 08 55 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 00 FD FF FF`
- evidence: n=1 @0xBE8EE0; strings "CPrediction::PostNetworkDataReceived", "PostNetworkDataReceived tick %d, ack %d cmds"

### PostProcessQuery
- found · rva `0x36C9F0` · va `0x7FFB3D7CC9F0` · resolve `NONE` · extra `0x0`
- prototype: `void *__fastcall PostProcessQuery(void *state, void *out, unsigned int key, void *def)`
- needle: `48 89 5C 24 08 66 41 0F 6E C8 48 8D 1D ? ? ? ? 66 0F 70 C9 00 4C 8B DA 4C 8B D1 0F 1F 40 00 45 33 C0 49 8B C2 66 66 0F 1F 84 00 00 00 00 00 66 0F 6F C1 66 0F 76 00 0F 50 C8 85 C9 75 0F 41 FF C0 48 83 C0 10 41 83 F8 02 72 E4`

### PostTakeoffClamp
- found · rva `0x8DD650` · va `0x7FFB3DD3D650` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ?? 48 8B 05 ?? ?? ?? ?? 80 78 58 00 75 61 0F 29 74 24 20 0F 57`
- evidence: n=1 @0x8DD650: v=maxspeed*1.1; if v<len(vel) scale= v/len; xrefs DoJump 0x8E8820 + 0x8C4410

### pParticleManager
- found · rva `0x22233E8` · va `0x7FFB3F6833E8` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ? ? ? ? 41 B8 ? ? ? ? F3 0F 11 74 24 ? 48 C7 44 24 ? ? ? ? ?`

### pPlantedC4s
- found · rva `0x9059D0` · va `0x7FFB3DD659D0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 48 89 74 24 20 57 48 83 EC 20 8B 51 3C`

### pPrediction
- found · rva `0x25605E0` · va `0x7FFB3F9C05E0` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8D 05 ? ? ? ? C3 CC CC CC CC CC CC CC CC 40 53 56 41 54`

### prediction_finish_move
- found · rva `0xA75130` · va `0x7FFB3DED5130` · resolve `NONE` · extra `0x0`
- needle: `C2 00 00 CC CC CC CC CC CC CC CC CC CC CC CC CC 48 8B C4 48 89 50 10 48 89 48 08 53 56 57 48 81 EC B0 00 00 00`

### prediction_player
- found · rva `0x2551490` · va `0x7FFB3F9B1490` · resolve `RIPREL_14` · extra `0x0`
- needle: `48 8B 47 38 48 8D 0D ? ? ? ? 48 89 05 ? ? ? ? 48 8D 15 ? ? ? ? 83 FD 03`

### prediction_process_movement
- found · rva `0xA713F0` · va `0x7FFB3DED13F0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 53 55 56 57 41 54 41 55 41 56 41 57 48 81 EC B8 00 00 00`

### prediction_reset_pawn
- found · rva `0x203BE0` · va `0x7FFB3D663BE0` · resolve `NONE` · extra `0x0`
- needle: `48 8B 11 48 85 D2 74 ?? 80 6A ?? ?? 75 ?? 48 8B 05 ?? ?? ?? ?? 8B 40 44 89 42 18`

### prediction_seed
- found · rva `0x21BED70` · va `0x7FFB3F61ED70` · resolve `RIPREL_2` · extra `0x0`
- needle: `8B 3D ?? ?? ?? ?? 48 8B 03 48 8B CB`

### prediction_set_pawn
- found · rva `0x202400` · va `0x7FFB3D662400` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ?? 57 48 83 EC 20 48 C7 01 00 00 00 00 48 8B FA 48 8B D9 48 85 D2 74 ?? 48 8B 02`

### prediction_set_state
- found · rva `0x15BEFC0` · va `0x7FFB3EA1EFC0` · resolve `NONE` · extra `0x0`
- needle: `8B 81 ?? ?? ?? ?? 84 D2 74 ?? FF C0 89 81 ?? ?? ?? ?? C3 83 E8 01 89 81 ?? ?? ?? ?? 75 ?? 80 B9`

### prediction_setup_move
- found · rva `0xA74EA0` · va `0x7FFB3DED4EA0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 55 56 57 41 54 41 55 41 56 41 57 48 83 EC 70 48 8D 05 ?? ?? ?? ?? 48 C7 44 24 38 B4 02 00 00`

### prediction_state
- found · rva `0x25464D0` · va `0x7FFB3F9A64D0` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ?? ?? ?? ?? 33 D2 8B 5B 38`

### PredictionErrorMaint
- found · rva `0xB04A30` · va `0x7FFB3DF64A30` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 55 53 41 55 41 56 48 8D 6C 24 98 48 81 EC 68 01 00 00 44 0F 29 B0 48 FF FF FF`

### PrepareCUserCmdBySequence
- found · rva `0x9549D0` · va `0x7FFB3DDB49D0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC 20 8B FA E8 ? ? ? ? 48 8B D8 44 8B C7`

### pResourceSystem
- found · rva `0x27976F0` · va `0x7FFB3FBF76F0` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ?? ?? ?? ?? 48 8D 55 ?? 45 33 C0 48 8B 01 FF 90 ?? ?? ?? ?? 48 8B F0`

### PressEdgeMachine
- found · rva `0xA78400` · va `0x7FFB3DED8400` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 40 4C 8B 42 40 48 8D 1D ?? ?? ?? ?? 45 33 C9 0F 29 74 24 30`
- evidence: n=1 @0xA78400

### process_input_event
- found · rva `0x1C5DD90` · va `0x7FFB3F0BDD90` · resolve `RIPREL_17` · extra `0x20`
- needle: `48 89 5C 24 08 57 48 83 EC 20 C6 41 08 00 48 8D 05 ?? ?? ?? ?? 48 89 01 48 8B D9`

### ProcessImpacts
- found · rva `0xA66680` · va `0x7FFB3DEC6680` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1809CEA50(_QWORD *a1, __int64 a2, __int64 a3)`
- needle: `48 8B C4 53 56 41 55`

### ProcessInterpolatedList
- found · rva `0xB05D40` · va `0x7FFB3DF65D40` · resolve `NONE` · extra `0x0`
- aliases: process_interpolated_list
- prototype: `__int64 __fastcall sub_180AAB1A0(__int64 a1, unsigned int a2, int a3, unsigned int a4)`
- needle: `4C 8B DC 49 89 5B 10 49 89 6B 18 49 89 73 20 57 41 54 41 57 48 83 EC ? 49 C7 43 B0 ? ? ? ?`

### ProcessMovement
- found · rva `0xA713F0` · va `0x7FFB3DED13F0` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_1809D9A30(__int64 a1, __int64 a2)`
- needle: `E8 ? ? ? ? 48 8B 06 48 8B CE FF 90 ? ? ? ? 48 85 DB`

### ProcessSubTickInput
- found · rva `0xB60D30` · va `0x7FFB3DFC0D30` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall ProcessSubTickInput(__int64 a1, int a2)`
- needle: `89 54 24 10 48 89 4C 24 08 53 56 57 48 83 EC 70`

### protobuf_serialize_to_array
- found · rva `0x1247B10` · va `0x7FFB3E6A7B10` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 55 56 57 48 81 EC 90`

### ProtobufAddToRepeatedPtrElement
- found · rva `0x122FB00` · va `0x7FFB3E68FB00` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 48 8B D9 48 8B FA 48 8B 49 ? 48 85 C9 74 ? 8B 01`

### pSensitivity
- found · rva `0xD5700` · va `0x7FFB3D535700` · resolve `NONE` · extra `0x0`
- needle: `40 55 48 8D AC 24 60 FE FF FF 48 81 EC A0 02 00 00 33 C9`

### pUiEngine
- found · rva `0x272E820` · va `0x7FFB3FB8E820` · resolve `RIPREL` · extra `0x0`
- aliases: Panorama_UiEnginePtr
- needle: `48 89 78 ? 48 89 0D ? ? ? ?`

### pViewMatrix
- found · rva `0x2565A20` · va `0x7FFB3F9C5A20` · resolve `RIPREL_3` · extra `0x0`
- aliases: view_matrix_ptr, view_matrix
- needle: `48 8D 0D ? ? ? ? 48 C1 E0 06`

### pViewRender
- found · rva `0x25662E0` · va `0x7FFB3F9C62E0` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 89 05 ? ? ? ? 48 8B C8 48 85 C0`

### pViewToProjectionMatrix
- found · rva `0x25659E0` · va `0x7FFB3F9C59E0` · resolve `RIPREL` · extra `0x0`
- needle: `48 89 4C 24 ? 4C 8D 0D ? ? ? ? 48 8B 0D`

### pVPhys2World
- found · rva `0x2223248` · va `0x7FFB3F683248` · resolve `RIPREL_3` · extra `0x0`
- aliases: VPhys2World_ptr, GameTraceManager
- needle: `4C 8B 25 ? ? ? ? 24`

### pWeaponC4
- found · rva `0x24C4550` · va `0x7FFB3F924550` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 15 ? ? ? ? 48 8B 5C 24 ? FF C0 89 05 ? ? ? ? 48 8B C6 48 89 34 EA 80 BE`

### pWorldToProjectionMatrix
- found · rva `0x2565A20` · va `0x7FFB3F9C5A20` · resolve `RIPREL` · extra `0x0`
- needle: `48 8D 0D ? ? ? ? 48 C1 E0 06`

### QueueSpawnEntity
- found · rva `0x15BA1A0` · va `0x7FFB3EA1A1A0` · resolve `NONE` · extra `0x0`
- needle: `40 56 57 41 56 48 83 EC 30 F7 42 30 00 08 00 00 49 8B F0 4C 8B F2 48 8B F9`

### read_frame_input
- found · rva `0xD057A0` · va `0x7FFB3E1657A0` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 4D 8B C5 8B D3`

### RegenerateWeaponSkin
- found · rva `0x803ED0` · va `0x7FFB3DC63ED0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_18078C2A0(__int64 a1, char a2)`
- needle: `40 55 53 41 57 48 8D AC 24 ? ? ? ? 48 81 EC ? ? ? ? 48 8B 05`

### RegenerateWeaponSkin_v2
- found · rva `0x9C0B0` · va `0x7FFB3D4FC0B0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_18078C2A0(__int64 a1, char a2)`
- needle: `48 83 EC ?? 80 64 24 38 ?? 48 8D 05 ?? ?? 78 ?? 48 89 44 24 30 4C 8D 0D ?? ?? ?? ?? 0F 57 C0 48 8D 44 24 40 0F 11 44 24`

### RegenerateWeaponSkins
- found · rva `0x82ACA0` · va `0x7FFB3DC8ACA0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 sub_1807B0D40()`
- needle: `48 83 EC ? E8 ? ? ? ? 48 85 C0 0F 84 ? ? ? ? 48 8B 10`

### remove_entity
- found · rva `0xFFFFFFFFCA2707DF` · va `0x7FFB076D07DF` · resolve `RIPREL_3` · extra `0x80`
- needle: `48 83 EC 28 48 85 C9 0F 84 A7 00 00 00 48 8B 51 10 8B 42 30 0F BA E0 0B 73 07 C1 E8 06 24 01 EB 26`

### RemoveLegs
- found · rva `0xE41C0` · va `0x7FFB3D5441C0` · resolve `NONE` · extra `0x0`
- needle: `4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D ?? ?? ?? ?? 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 BA FF FF FF FF 45 33 C0 0F 11 4C 24 47 0F 11 44 24 57 49 89 43 B0 49 89 43 B8 49 89 43 C0 49 89 43 C8 49 89 43 D0 41 88 43 E8 49 89 43 E0 66 41 89 43 D8 E8 ?? ?? ?? ?? 48 8D 44 24 30 C6 44 24 34 01 45 33 C9 48 89 44 24 20 45 33 C0 C6 44 24 37 01 48 8D 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? E8 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? 48 81 C4 B8 00 00 00 E9 ?? ?? ?? ?? CC 4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D ?? ?? ?? ?? 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 BA FF FF FF FF 45 33 C0 0F 11 4C 24 47 0F 11 44 24 57 49 89 43 B0 49 89 43 B8 49 89 43 C0 49 89 43 C8 49 89 43 D0 41 88 43 E8 49 89 43 E0 66 41 89 43 D8 E8 ?? ?? ?? ?? 48 8D 44 24 30 C6 44 24 34 01 45 33 C9 48 89 44 24 20 41 B8 08`
- evidence: 14184: disps masked + smart-grown n=1 @0xE41C0: convar-registration ctor for "cl_firstperson_legs"
- evidence: (only legs-related name among the 34 sibling convar ctors; matches the published needle's body).

### render_decals
- found · rva `0x38A550` · va `0x7FFB3D7EA550` · resolve `NONE` · extra `0x0`
- needle: `40 53 55 56 41 56 41 57 48 83 EC 60 48 8D 05 ?? ?? ?? ?? 48 C7 44 24 28 83 04 00 00`

### render_game_system_storage
- found · rva `0x23B7B00` · va `0x7FFB3F817B00` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ?? ?? ?? ?? 41 8B D6 E8 ?? ?? ?? ?? 41 8B 5F`

### render_scope
- found · rva `0x8E1F90` · va `0x7FFB3DD41F90` · resolve `NONE` · extra `0x0`
- aliases: RenderScope
- needle: `48 8B C4 53 57 48 83 EC 68 48 8B FA`
- evidence: restored 7291792 original (f244c12 wrongly copied RegenerateWeaponSkin's needle -> 0x53860); external RenderScope sig n=1 @0x8E0550, no other row covers it

### render_smoke
- found · rva `0xD206F0` · va `0x7FFB3E1806F0` · resolve `NONE` · extra `0x0`
- needle: `48 89 54 24 10 55 57 41 54 48 8D AC 24 ? ? ? ? 48 81 EC C0 07 00 00 48 8B 05 ? ? ? ? 4C`

### render_view
- found · rva `0x3CD290` · va `0x7FFB3D82D290` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 55 56 57 41 54 41 55 41 56 41 57 48 8B EC 48 83 EC 70 48 8D 05 ?? ?? ?? ?? 48 C7`

### RenderCrosshair
- found · rva `0x82AB80` · va `0x7FFB3DC8AB80` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC 20 48 8B D9 E8 ? ? ? ? 48 85 C0 0F 84`
- evidence: added 14183: n=1 @0x829140 bool crosshair gate, sole caller 0xEADFC1

### RenderDecals
- found · rva `0x11D24B0` · va `0x7FFB3E6324B0` · resolve `NONE` · extra `0x0`
- needle: `44 88 4C 24 20 55 53 41 54 41 55`

### RenderSmoke
- found · rva `0xD206F0` · va `0x7FFB3E1806F0` · resolve `NONE` · extra `0x0`
- needle: `48 89 54 24 10 55 57 41 54 48 8D AC 24 40 F9 FF FF 48 81 EC C0 07 00 00 48 8B 05 ?? ?? ?? ?? 4C 8B E2 48 8B BD 08 07 00 00 80 78 58 00 74 1D 48 8D 8F F0 01 00 00`
- evidence: --- blegacyatt additions (valid build 14178, 1/1 per IDA) ---

### RepeatedPtrField_AddAllocatedForParse
- found · rva `0x122FB00` · va `0x7FFB3E68FB00` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 48 8B D9 48 8B FA 48 8B 49 ? 48 85 C9 74 ? 8B 01`

### ReportHit
- found · rva `0x67AFA0` · va `0x7FFB3DADAFA0` · resolve `REL32_1` · extra `0x0`
- aliases: parse_report_hit
- prototype: `char __fastcall sub_180602290(_QWORD *a1)`
- needle: `E8 ? ? ? ? 48 8B AC 24 D8 00 00 00 48 81 C4`

### ResetPredictionCommand
- found · rva `0xA67190` · va `0x7FFB3DEC7190` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? B9 ? ? ? ? E8 ? ? ? ? 48 C7 05`

### RestoreEntityToPredSlot
- found · rva `0xBEDE00` · va `0x7FFB3E04DE00` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall RestoreEntityToPredictedSlot(...)`
- needle: `48 8B C4 44 89 40 18 55 48 8D A8 68 FE FF FF 48 81 EC 90 02 00 00 48 89 58 08`
- evidence: n=1 @0xBEDE00; string "restoretopred:slot %04d"; callers NetUpdatePreStart + CPrediction::Update

### ScreenTransform
- found · rva `0xC1A390` · va `0x7FFB3E07A390` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180BB2BB0(__int64 a1, __int64 a2)`
- needle: `48 89 74 24 ? 57 48 83 EC ? 48 83 3D ? ? ? ? ? 48 8B FA`

### SendChatMessage
- found · rva `0x11A3540` · va `0x7FFB3E603540` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ? ? ? ? 49 8B 4E 20 BA ? ? ? ?`

### SequenceActivity
- found · rva `0x177BAA0` · va `0x7FFB3EBDBAA0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 8B DA 48 8B F1 E8 ?? ?? ?? ?? BA 00 10 00 00 48 8B`
- evidence: added 14183: n=1 @0x1778400

### serialize_move_crc
- found · rva `0x122F5B0` · va `0x7FFB3E68F5B0` · resolve `NONE` · extra `0x0`
- aliases: oSetMessageData
- needle: `48 89 5C 24 ?? 55 56 57 48 83 EC 30 49 8B C0 48 8B FA 48 8B F1 48 8B 09 F6 C1 03`

### SerializeUserCmd
- found · rva `0x961740` · va `0x7FFB3DDC1740` · resolve `NONE` · extra `0x0`
- needle: `40 55 56 41 57 48 83 EC 60 8B 4A 20 45 33 FF 44 8B 42 30`

### set_bodygroup
- found · rva `0x963A40` · va `0x7FFB3DDC3A40` · resolve `NONE` · extra `0x0`
- needle: `85 D2 0F 88 ?? ?? ?? ?? 55 56 57`

### set_glocals_handler
- found · rva `0xB80D2C` · va `0x7FFB3DFE0D2C` · resolve `NONE` · extra `0x0`
- needle: `48 89 15 ?? ?? ?? ?? 48 89 42`

### set_player_model
- found · rva `0xFFFFFFFFD6BE169B` · va `0x7FFB1404169B` · resolve `REL32_1` · extra `0x0`
- needle: `48 8D 15 ?? ?? ?? ?? 48 8B CB E8 ?? ?? ?? ?? 48 8B D7 48 8B CB`

### set_shader_param
- found · rva `0x16A490` · va `0x7FFB3D5CA490` · resolve `REL32_1` · extra `0x0`
- aliases: CS_SetShaderParam
- needle: `E8 ? ? ? ? 49 8B 06 48 8D 4D D0`

### set_shader_param_i
- found · rva `0x16A280` · va `0x7FFB3D5CA280` · resolve `NONE` · extra `0x0`
- aliases: CS_SetShaderParamI
- needle: `48 89 6C 24 ?? 48 89 74 24 ?? 57 48 83 EC 20 66 0F 6E CA 41 8B F0`

### set_voice_data
- found · rva `0xA1ABB0` · va `0x7FFB3DE7ABB0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 48 89 7C 24 18 55 41 54 41 55 41 56 41 57 48 8D AC 24 A0 CF FF FF B8 60 31 00 00 E8 ? ? ? ? 48 2B E0 4C 8B B5 B0 30 00 00`

### SetAbsOrigin_Pawn
- found · rva `0x22AF00` · va `0x7FFB3D68AF00` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18021EF50(__int64 a1, __int64 a2)`
- needle: `48 89 5C 24 ? 57 48 83 EC ? ? ? ? 48 8B FA 48 8B D9 FF 90 ? ? ? ? 84 C0 0F 85`

### SetAnimLayers
- found · rva `0x931390` · va `0x7FFB3DD91390` · resolve `NONE` · extra `0x0`
- needle: `40 57 41 54 41 55 48 81 EC F0 00 00 00 48 83 B9 50 04 00 00 00 4C 8B E1`
- evidence: added 14183: n=1 @0x92F9F0

### SetAttribute
- found · rva `0x16A716` · va `0x7FFB3D5CA716` · resolve `NONE` · extra `0x0`
- prototype: `unsigned __int64 __fastcall sub_180170F40(__m128i *a1, unsigned int a2, __int64 a3)`
- needle: `66 66 0F 1F 84 00 00 00 00 00 66 0F 6F C1 66 0F 76 01 44 0F 50 C0 45 85 C0 75 35 FF C2 48 83 C1 10 83 FA 01 72 E4 EB 3F 48 63 C1 41 8B 04 82 42 8D 0C 88 83 F9 08`

### SetBodyGroup
- found · rva `0x963A40` · va `0x7FFB3DDC3A40` · resolve `NONE` · extra `0x0`
- aliases: CBaseModelEntity::SetBodyGroup, set_bodygroup
- prototype: `void __fastcall sub_18091F800(__int64 a1, int a2, int a3)`
- needle: `85 D2 0F 88 ? ? ? ? 55 56 57 48 83 EC 60 41`

### SetBodygroup
- found · rva `0x963A40` · va `0x7FFB3DDC3A40` · resolve `NONE` · extra `0x0`
- aliases: set_bodygroup, SetBodyGroup
- prototype: `void __fastcall sub_18091F800(__int64 a1, int a2, int a3)`
- needle: `85 D2 0F 88 ? ? ? ? 55 56 57`

### SetBodyGroup_inv
- found · rva `0x94B7D0` · va `0x7FFB3DDAB7D0` · resolve `NONE` · extra `0x0`
- needle: `48 89 6C 24 20 57 48 83 EC 60 0F B6 42 18 48 8B FA 48 8B E9 3C 1E 74 5C 3C 02`

### SetCollisionBounds
- found · rva `0x882C50` · va `0x7FFB3DCE2C50` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180803980(__int64 a1, __int64 *a2)`
- needle: `48 83 EC ? F2 0F 10 02 8B 42 08`

### SetDynamicAttributeValue
- found · rva `0x10DE270` · va `0x7FFB3E53E270` · resolve `REL32_1` · extra `0x0`
- prototype: `__int64 __fastcall sub_181004F60(__int64 a1, __int64 a2, _DWORD *a3)`
- needle: `E9 ? ? ? ? CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC 49 8B C0 48 8B CA 48 8B D0`

### SetDynamicAttributeValue_raw
- found · rva `0x1155BAC` · va `0x7FFB3E5B5BAC` · resolve `NONE` · extra `0x0`
- needle: `E9 ? ? ? ? CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC 49 8B C0 48 8B CA 48 8B D0`

### SetItemItemIdFunction
- found · rva `0xE5ABF0` · va `0x7FFB3E2BABF0` · resolve `RIPREL` · extra `0x0`
- needle: `CF 48 8B D0 48 8B 5C 24 ? 48 83 C4 ? 5F E9 ? ? ? ?`

### SetLocalAngles
- found · rva `0xA116D0` · va `0x7FFB3DE716D0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ?? 48 89 6C 24 ?? 48 89 74 24 ?? 57 48 83 EC ?? F2 0F 10 02 48 8D B9 ?? ?? ?? ?? 8B 42 08 48 8B F2 48 8B D9`
- evidence: n=1 @0xA116D0 size 0x1A3: copies Vector arg (12B) to this+0xB8, propagates to this+0xF0, rebuilds matrix at this+0x20/+0x10

### SetLocalPlayerReady
- found · rva `0xFEF300` · va `0x7FFB3E44F300` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180F5ABF0(__int64 a1, __int64 a2)`
- needle: `40 53 48 83 EC 20 48 8B DA 48 8D 15 ? ? ? ? 48 8B CB FF`

### SetLocalScale
- found · rva `0xA119E0` · va `0x7FFB3DE719E0` · resolve `NONE` · extra `0x0`
- needle: `F3 0F 10 91 ?? ?? ?? ?? 0F 2E D1 7A ?? 75 ?? F3 0F 10 81 ?? ?? ?? ?? 0F 2E C1 7A ?? 74 ?? 0F 2E D1 7A ?? 74 ?? F3 0F 11 89 ?? ?? ?? ?? 0F 28 D1 F3 0F 11 91 ?? ?? ?? ?? E9`
- evidence: --- user-provided (old convo), verified n=1 on build 14186, IDA identity checked ---
- evidence: n=1 @0xA119E0 size 0x3E: guard setter, writes this+0xC4 & this+0xFC floats, tail calls MarkDirty sub_1809F8CD0

### SetMeshGroupMask
- found · rva `0xAC4760` · va `0x7FFB3DF24760` · resolve `NONE` · extra `0x0`
- aliases: weapon_set_mesh_group_mask
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8D 99 ? ? ? ? 48 8B 71`

### SetModel
- found · rva `0x964D70` · va `0x7FFB3DDC4D70` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180934CA0(__int64 a1, __int64 a2)`
- needle: `40 53 48 83 EC 20 48 8B D9 4C 8B C2 48 8B 0D ? ? ? ? 48 8D 54 24 40 48 8B 01 FF 50 60 48 8B 54 24 40 48 8B CB E8 ? ? ? ?`

### SetOrigin
- found · rva `0xA11880` · va `0x7FFB3DE71880` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 56 48 83 EC 20 48 8B D9 48 8B F2 48 83 E9 80 E8 ?? ?? ?? ?? 84 C0`

### SetParticleData
- found · rva `0xA125F0` · va `0x7FFB3DE725F0` · resolve `NONE` · extra `0x0`
- aliases: particle_set_control_point
- needle: `48 83 EC 58 F3 41 0F 10 51 04 F3 41 0F 10 09 F3 41 0F 10 59 08 4C 8D 4C 24 30`

### SetPlayerModel
- found · rva `0x7E0109` · va `0x7FFB3DC40109` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_1807A36A0(__int64 a1, const char *a2)`
- needle: `48 8D 15 ? ? ? ? 48 8B CB E8 ? ? ? ? 48 8B D7 48 8B CB`

### SetPlayerReady
- found · rva `0xFEF300` · va `0x7FFB3E44F300` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180F1DD90(__int64 a1, __int64 a2)`
- needle: `40 53 48 83 EC 20 48 8B DA 48 8D 15 ? ? ? ? 48 8B CB FF 15 ? ? ? ? 85 C0 75 14 BA`

### SetPlayerVoiceVolume
- found · rva `0xFEF6C0` · va `0x7FFB3E44F6C0` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 48 8B 05 ? ? ? ? 0F 29 74 24`

### SetPredictionCommand
- found · rva `0xA76D70` · va `0x7FFB3DED6D70` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 48 8B DA E8 ? ? ? ? 48 8B F8 48 85 C0 74`

### SetSceneObjectAttributeFloat4
- found · rva `0x16A6B0` · va `0x7FFB3D5CA6B0` · resolve `RIPREL` · extra `0x0`
- prototype: `unsigned __int64 __fastcall sub_1801702B0(__m128i *a1, unsigned int a2, __m128i *a3)`
- needle: `E8 ? ? ? ? F3 0F 10 47 6C 4C 8D 44 24 30 0F C6 C0 00 BA 00 51 8B B0 0F 11 44 24 30 48 8B CB 66 0F`

### SetSequence
- found · rva `0x9A80B0` · va `0x7FFB3DE080B0` · resolve `NONE` · extra `0x0`
- prototype: `void(__fastcall*)(void* prop, const char* seq, int loopMode)`
- needle: `48 85 D2 0F 84 ?? ?? ?? ?? 55 56 41 56 48 83 EC 50 C6 81 ?? ?? 00 00 00 45 8B F0 80 3A 00`

### SetTraceData
- found · rva `0x84E170` · va `0x7FFB3DCAE170` · resolve `REL32_1` · extra `0x0`
- aliases: game_scene_node_set_mesh_group
- prototype: `__int64 __fastcall sub_18080E2D0(int *a1, _OWORD *a2)`
- needle: `E8 ? ? ? ? 8B 85 ? ? ? ? 48 8D 54 24 ? F2 0F 10 85 ? ? ? ? 89 44 24 ?`

### SetTraceInit
- found · rva `0xB5E2A0` · va `0x7FFB3DFBE2A0` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 80 79 0C 00 48 8B D9 74 3C 48 8B 0D ?? ?? ?? ?? 48 8D`

### SetTypeKV3
- found · rva `0x19B1150` · va `0x7FFB3EE11150` · resolve `NONE` · extra `0x0`
- prototype: `unsigned __int64 *__fastcall sub_1818670E0(unsigned __int64 *a1, unsigned __int8 a2, unsigned __int8 a3)`
- needle: `40 53 48 83 EC 30 80 FA 06 0F B6 C2 41 B9 16 00 00 00 48 8B D9 44 0F 45 C8`

### setup_bone_matrices
- found · rva `0x177768C` · va `0x7FFB3EBD768C` · resolve `NONE` · extra `0x0`
- aliases: oGetBoneParent
- needle: `E8 ? ? ? ? 41 0F 10 14 3F`

### setup_fog
- found · rva `0x26BC30` · va `0x7FFB3D6CBC30` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 7C 24 10 55 48 8D AC 24 60 FD FF FF 48 81 EC A0 03 00 00 33 FF 0F 57 C0 BA E5 84 AD B3 48 89 3D`

### SetupCmd
- found · rva `0x942040` · va `0x7FFB3DDA2040` · resolve `NONE` · extra `0x0`
- aliases: get_usercmd_base
- prototype: `__int64 __fastcall sub_1808BAF20(__int64 a1)`
- needle: `48 83 EC 28 E8 ? ? ? ? 8B 80`

### SetupMapInfo
- found · rva `0xD30060` · va `0x7FFB3E190060` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 89 58 ? 48 89 68 ? 48 89 70 ? 57 48 81 EC ? ? ? ? 0F 29 70 ? 48 8B EA 0F 29 78 ? 45 33 C0`

### SetupMove
- found · rva `0xDD0100` · va `0x7FFB3E230100` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180D1D0E0(__int64 a1, int *a2)`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 56 57 41 56 48 83 EC ? 48 8B EA 4C 8B F1 E8 ? ? ? ? 48 8D 15`

### SetupMovementMoves
- found · rva `0x125763F` · va `0x7FFB3E6B763F` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_181186C10(__int64 a1, __int64 a2, __int64 a3, __int64 a4)`
- needle: `48 8B ? E8 ? ? ? ? 48 8B 5C 24 ? 48 8B 6C 24 ? 48 83 C4 30`

### SetViewAngle
- found · rva `0xB81460` · va `0x7FFB3DFE1460` · resolve `NONE` · extra `0x0`
- aliases: oSetViewAngle, set_view_angles
- prototype: `void __fastcall sub_180AE4CE0(__int64 a1, int a2, __int64 *a3)`
- needle: `85 D2 75 3D 48 63 81 ? ? ? ?`

### SetViewAngles
- found · rva `0xB81460` · va `0x7FFB3DFE1460` · resolve `NONE` · extra `0x0`
- aliases: set_view_angles
- needle: `85 D2 75 ? 48 63 81`

### SetViewAngles
- found · rva `0xB81460` · va `0x7FFB3DFE1460` · resolve `NONE` · extra `0x0`
- aliases: set_view_angles
- needle: `85 D2 75 ? 48 63 81`

### SharedRandomFloat
- found · rva `0xAC5E80` · va `0x7FFB3DF25E80` · resolve `NONE` · extra `0x0`
- needle: `4C 8B DC 49 89 5B 08 49 89 73 10 57 48 81 EC 00 01 00 00 8B 05 ? ? ? ? 48 8D 54 24 40`

### ShouldShowHudElements
- found · rva `0xFCED20` · va `0x7FFB3E42ED20` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ?? 55 48 8B EC 48 83 EC 40 48 8D 05 ?? D7 FF FF`

### ShowFairPlayGuidelinesForCooldown
- found · rva `0xFF0500` · va `0x7FFB3E450500` · resolve `NONE` · extra `0x0`
- needle: `8B 05 ? ? ? ? 32 D2`

### ShowMessageBox
- found · rva `0xD53590` · va `0x7FFB3E1B3590` · resolve `NONE` · extra `0x0`
- needle: `44 88 4C 24 ? 53 41 56`

### Shutdown
- found · rva `0xB82250` · va `0x7FFB3DFE2250` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 81 EC ? ? ? ? 8B 0D`

### simulation_player
- found · rva `0x8F12330` · va `0x7FFB46372330` · resolve `RIPREL_3` · extra `0x0`
- needle: `4C 8B DC 49 89 5B 08 49 89 6B 10 49 89 73 18 57 48 83 EC 60 49 C7 43 C0 69 01 00 00 48 8D 05 ?? ?? ?? ??`

### SOCreated", // Tightened: 87→1 match with prologue+suffix in build 14176
- found · rva `0x843950` · va `0x7FFB3DCA3950` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall SOCreated(uintptr_t, uint64_t, uintptr_t, int)`
- needle: `48 89 5C 24 08 48 89 74 24 18 57 48 83 EC 30 0F 10 02 48 8B DA 49 8B F8 48 8D 54 24 20 48 8B F1 0F 29 44 24 20 E8 ? ? ? ? 48 8B 03 48 8D 4C 24 48 48 89 44 24 48 E8 ? ? ? ? 48 8B 07 48 8B CF FF 50 08 83 F8 01 75`

### SomeTimingFromPawn
- found · rva `0xAF1230` · va `0x7FFB3DF51230` · resolve `NONE` · extra `0x0`
- aliases: GetSomeTiming
- prototype: `float __fastcall sub_180A572B0(__int64 a1, int a2, unsigned int a3)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 49 63 D8 48 8B F1`

### Spawner_PerTickOrchestrator
- found · rva `0x8060A0` · va `0x7FFB3DC660A0` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180BFCE90(_QWORD *a1)`
- needle: `4C 8B DC 55 53 49 8D AB 68 FF FF FF`

### SpawnNameTagModule
- found · rva `0x802910` · va `0x7FFB3DC62910` · resolve `NONE` · extra `0x0`
- needle: `40 55 53 56 48 8D AC 24 ? ? ? ? 48 81 EC ? ? ? ? 48 8B DA 48 8B F1 48 85 C9 75`

### SpectatorInput
- found · rva `0x854F20` · va `0x7FFB3DCB4F20` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1807D92E0(_DWORD *a1, __int64 a2, unsigned int a3)`
- needle: `48 89 5C 24 10 55 56 57 41 56 41 57 48 8B EC 48 83 EC ? 48 8B 01 41 8B F0 48 8B DA 48 8B F9 FF 90 F0 00 00 00 85 C0 0F`

### spread_seed_gen
- found · rva `0xD23910` · va `0x7FFB3E183910` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 81 EC F0 00 00 00 F3 0F 10`

### SpreadSeedGen
- found · rva `0xD23910` · va `0x7FFB3E183910` · resolve `NONE` · extra `0x0`
- aliases: spread_seed_gen
- prototype: `__int64 __fastcall sub_180C7E2D0(__int64 a1, __int64 a2, int a3)`
- needle: `48 89 5C 24 08 57 48 81 EC F0 00 00 00 F3 0F 10 0A 48 8D 8C 24 10 01 00 00 41 8B D8 48 8B FA E8`

### StartHierarchicalAttachment
- found · rva `0xA17C10` · va `0x7FFB3DE77C10` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 48 89 74 24 20 57 41 54 41 55 41 56 41 57 48 83 EC 30 48 8B F9 8B`

### StartMatchmaking
- found · rva `0xF86100` · va `0x7FFB3E3E6100` · resolve `NONE` · extra `0x0`
- needle: `40 55 48 8D AC 24 70 FF FF FF 48 81 EC 90 01 00 00 48 8B 0D ?? ?? ?? ?? 48 8B 01 FF 50 78 48 85 C0 0F 85 D8 05 00 00`

### StopMatchmaking
- found · rva `0xFB7A50` · va `0x7FFB3E417A50` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 48 8B D9 FF 15 ?? ?? ?? ?? 2B 43 1C 8B C8 48 B8 77 BE 9F 1A 2F DD 24 06`

### StorePredictionResults
- found · rva `0xBF30D0` · va `0x7FFB3E0530D0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall StorePredictionResults(...)`
- needle: `48 8B C4 48 81 EC 98 00 00 00 48 89 58 08 48 89 68 10 48 8B EA 48 89 70 18`
- evidence: n=1 @0xBF30D0; literal strings "StorePredictionResults"/"save"/"savedata"

### string_copy
- found · rva `0x147CC0` · va `0x7FFB3D5A7CC0` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 0F 10 45 88`

### SubmitCommendation
- found · rva `0xFF5B30` · va `0x7FFB3E455B30` · resolve `NONE` · extra `0x0`
- needle: `48 89 74 24 ? 55 57 41 56 48 8D 6C 24 ? 48 81 EC ? ? ? ? 48 8B CA`

### SubmitPlayerReport
- found · rva `0xFF5F70` · va `0x7FFB3E455F70` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 56 48 83 EC ? 48 8B CA`

### SubtickAdmissionGate
- found · rva `0xA77EE0` · va `0x7FFB3DED7EE0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 4C 89 44 24 18 55 56 57 41 54 41 55 41 56 41 57 48 81 EC 80 00 00 00`
- evidence: n=1 @0xA77EE0

### TestSurfaces
- found · rva `0x886130` · va `0x7FFB3DCE6130` · resolve `NONE` · extra `0x0`
- aliases: trace_bullet
- prototype: `void __fastcall sub_180806E30(__int64 a1, float a2, float a3, float a4, int a5, int a6, __int64 a7)`
- needle: `40 53 57 41 56 48 83 EC 50 8B`

### thirdperson_off_handler
- found · rva `0xB646B0` · va `0x7FFB3DFC46B0` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 28 48 8B 0D ? ? ? ? 48 8D 54 24 ? 48 8B 01 FF 90 ? ? ? ? 83 7C 24 ? 00 75 ? 48 8B 05 ? ? ? ? C6 80 29 02 00 00 00 C7 80 A8 06 00 00 00 00 00 00`

### thirdperson_on_handler
- found · rva `0xB64790` · va `0x7FFB3DFC4790` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 38 48 8B 0D ? ? ? ? 48 8D 54 24 ? 48 8B 01 FF 90 ? ? ? ? 83 7C 24 ? 00 0F 85 ? ? ? ? 4C 8B 05 ? ? ? ? 41 8B 80 50 0B 00 00`

### thirdperson_update
- found · rva `0xD1F6B` · va `0x7FFB3D531F6B` · resolve `NONE` · extra `0x0`
- needle: `0F 57 C0 48 8D 05 ?? ?? ?? ?? 48 89 44 24 30 48 8D 44 24 40 0F 11 44 24 40 48 89 44 24 28 0F 28 44 24 30 48 C7 44 24 20 00 40 00 20 66 0F 7F 44 24 30`

### ThirdPersonOffHandler
- found · rva `0xB646B0` · va `0x7FFB3DFC46B0` · resolve `NONE` · extra `0x0`
- aliases: thirdperson_off_handler
- prototype: `__int64 sub_180B07860()`
- needle: `48 83 EC 28 48 8B 0D ? ? ? ? 48 8D 54 24 ? 48 8B 01 FF 90 ? ? ? ? 83 7C 24 ? 00 75 ? 48 8B 05 ? ? ? ? C6 80 29 02 00 00 00 C7 80`

### ThirdPersonOnHandler
- found · rva `0xB64790` · va `0x7FFB3DFC4790` · resolve `NONE` · extra `0x0`
- aliases: thirdperson_on_handler
- prototype: `__int64 sub_180B07940()`
- needle: `48 83 EC 38 48 8B 0D ? ? ? ? 48 8D 54 24 ? 48 8B 01 FF 90 10 03 00 00 83 7C 24 ? 00 0F 85 ? ? ? ? 4C 8B 05 ? ? ? ? 41 8B 80 50 0B`

### TickbaseWrite
- found · rva `0xA53D60` · va `0x7FFB3DEB3D60` · resolve `NONE` · extra `0x0`
- needle: `80 21 FE 44 08 09 41 0F B6 C1 83 F0 01 44 89 81 D8 00 00 00 44 2B C0 C7 81 DC 00 00 00 00 00 00 00`
- evidence: n=1 @0xA53D60

### trace_bullet
- found · rva `0x886130` · va `0x7FFB3DCE6130` · resolve `NONE` · extra `0x0`
- needle: `40 53 57 41 56 48 83 EC 50 8B 84 24`

### trace_bullet_data_init
- found · rva `0x883B00` · va `0x7FFB3DCE3B00` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 41 56 41 57 48 83 EC ? F2 0F 10 02 4D 8D 71 08 F2 0F 11 81 F8 1C 00 00 49 8B F1 8B`

### trace_bullet_update
- found · rva `0x886250` · va `0x7FFB3DCE6250` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ? ? ? ? F3 44 0F 10 5D 74`
- evidence: restored original client.dll call-site sig (82ba72b wrongly copied server TraceBullet's); suffix F3 44 0F 10 ?D 74 = orig 14177 `F3 44 0F 10 65 74`; n=1 @0x8A0AA3 -> GetTraceInfo_v2 slot (dedup trace_bullet_update==0x846350)

### trace_filter_init
- found · rva `0x3521B0` · va `0x7FFB3D7B21B0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ?? 48 89 74 24 ?? 57 48 83 EC ?? 0F B6 41 ?? 33 FF 24`

### trace_filter_set_collision
- found · rva `0x8EC854` · va `0x7FFB3DD4C854` · resolve `REL32_1` · extra `0x0`
- needle: `41 B8 00 01 00 00 E8 ?? ?? ?? ?? 4C 39 7F 38`

### trace_hull
- found · rva `0x22F770` · va `0x7FFB3D68F770` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 0F 2F 75 4C`

### trace_penetrate
- found · rva `0x8A2230` · va `0x7FFB3DD02230` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 44 89 48 20 48 89 50 10 48`

### trace_ray
- found · rva `0xA1A6A0` · va `0x7FFB3DE7A6A0` · resolve `NONE` · extra `0x0`
- needle: `48 89 54 24 10 48 89 4C 24 08 55 53 56 57 41 54 41 56 41 57 48 8D AC 24 F0 DB FF FF B8 10 25 00 00 E8 ? ? ? ? 48 2B E0 48 8D 05 ? ? ? ?`

### trace_to_exit
- found · rva `0x883B00` · va `0x7FFB3DCE3B00` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57 41 56 41 57 48 83 EC 40 F2 0F 10 02`

### TraceCreate
- found · rva `0x883B00` · va `0x7FFB3DCE3B00` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180842880(__int64 a1, __int64 a2, int a3, __int64 a4, int a5, char a6)`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 41 56 41 57 48 83 EC ? F2 0F 10 02 4D 8D 71 08`

### TraceGetInfo
- found · rva `0x886250` · va `0x7FFB3DCE6250` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180844F90(__int64 a1, __int64 a2, float a3, unsigned __int64 *a4)`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 81 EC ? ? ? ? 48 8B E9 0F 29 74 24 ? 48 8B CA 49 8B F9`

### TraceHandleBulletPen
- found · rva `0x8A2230` · va `0x7FFB3DD02230` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_1808211F0(__int64 a1, float *a2, __int64 a3, int a4, __int64 a5)`
- needle: `48 8B C4 44 89 48 20 48 89 50 10 48 89 48 08 55 57 41 57`

### TraceInitData
- found · rva `0x87F820` · va `0x7FFB3DCDF820` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180800580(__int64 a1)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC 20 48 8D 79 ? 33 F6 C7 47`

### TraceInitFilter
- found · rva `0x3521B0` · va `0x7FFB3D7B21B0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18032BBF0(__int64 a1, _DWORD *a2, __int64 a3, char a4, char a5)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 0F B6 41 ? 33 FF 24`

### TraceInitInfo
- found · rva `0x1775CC0` · va `0x7FFB3EBD5CC0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1815FC2A0(__int64 a1)`
- needle: `40 55 41 55 41 57 48 83 EC 30`

### TracePlayerBBox
- found · rva `0x8E1150` · va `0x7FFB3DD41150` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180B70E30(__int64 a1, __int64 *a2, __int64 *a3)`
- needle: `48 89 74 24 18 55 57 41 54 41 55 41 56 48 8D AC 24`

### TraceShape
- found · rva `0xA1A6A0` · va `0x7FFB3DE7A6A0` · resolve `NONE` · extra `0x0`
- needle: `48 89 54 24 10 48 89 4C 24 08 55 53 56 57 41 54 41 56 41 57 48 8D AC 24 F0 DB FF FF`

### TraceShape_Client_Long
- found · rva `0xA1A6A0` · va `0x7FFB3DE7A6A0` · resolve `NONE` · extra `0x0`
- needle: `48 89 54 24 10 48 89 4C 24 08 55 53 56 57 41 54 41 56 41 57 48 8D AC 24 ? ? ? ? B8 ? ? ? ? E8`

### TraceToExit
- found · rva `0x883B14` · va `0x7FFB3DCE3B14` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180804900(__int64 a1, __int64 a2, int a3, __int64 a4, int a5, char a6)`
- needle: `48 83 EC 40 F2 0F 10 02 4D 8D 71 08 F2 0F 11 81`

### TransformScale3dVMT
- found · rva `0x1CBB2B8` · va `0x7FFB3F11B2B8` · resolve `RIPREL` · extra `0x0`
- needle: `48 8D 0D ? ? ? ? F3 0F 10 4B ? F3 0F 10 43`

### TransformTranslate3dVMT
- found · rva `0x1CBB278` · va `0x7FFB3F11B278` · resolve `RIPREL` · extra `0x0`
- needle: `00 00 80 00 48 8D 05 ? ? ? ? 48 C7 42 ? 00`

### UnknownParticleFunction
- found · rva `0xA12AE0` · va `0x7FFB3DE72AE0` · resolve `NONE` · extra `0x0`
- needle: `40 56 48 83 EC ? 41 8B F0`

### UnlockInventory
- found · rva `0x76C8A0` · va `0x7FFB3DBCC8A0` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_1807011C0(__int64 a1)`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B E9 48 8B 0D ? ? ? ? ? ? ? FF 50`

### UntrustedFlagSetter
- found · rva `0x1501E5` · va `0x7FFB3D5B01E5` · resolve `NONE` · extra `0x0`
- needle: `74 26 C6 05 ? ? ? ? 01 33 C0 83 F8 01`

### update_fov_sensitivity
- found · rva `0xCD8880` · va `0x7FFB3E138880` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 48 89 7C 24 18 55 41 56 41 57 48 8D AC 24 60 ED FF FF B8 A0 13 00 00 E8 ? ? ? ? 48 2B`

### update_glow_scene
- found · rva `0xB61A30` · va `0x7FFB3DFC1A30` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 48 89 7C 24 20 41 56 48 81 EC ? ? ? ? 48 8B EA 48 8B F9 E8`

### UpdateAimAngles
- found · rva `0xB86340` · va `0x7FFB3DFE6340` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC 20 48 8B EA 48 8D 59 20 48 8B F9 48 8D 71 40`
- evidence: added 14183: n=1 @0xB84970 sole QAngle writer on CreateMovePre path (same fn as angle_writer)

### UpdateGlobalVars
- found · rva `0xB80D10` · va `0x7FFB3DFE0D10` · resolve `NONE` · extra `0x0`
- aliases: GlobalVars_ptr_alt, GlobalVars
- prototype: `void *__fastcall sub_180AE4730(__int64 a1, void *a2)`
- needle: `48 8B 0D ? ? ? ? 4C 8D 05 ? ? ? ? 48 85 D2`

### UpdateOnRemove
- found · rva `0x15DD1F0` · va `0x7FFB3EA3D1F0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 40 48 8B D9 C6 05 ? ? ? ? 01 48 8B 49`

### UpdatePostProcessing
- found · rva `0xFF3660` · va `0x7FFB3E453660` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180F5EDA0(__int64 a1, _BYTE *a2)`
- needle: `48 85 D2 0F 84 ? ? ? ? 48 89 5C 24 08 57 48 83 EC ? 80 3A 00 48 8B DA 48 8B F9 0F 84 ? ? ? ?`

### UpdateSessionSettings
- found · rva `0xFFB710` · va `0x7FFB3E45B710` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC 20 48 8B 0D ?? ?? ?? ?? 48 8B DA 48 8B 01`

### UpdateSkybox
- found · rva `0x270F00` · va `0x7FFB3D6D0F00` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18025A850(__int64 a1)`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 48 8B F9 E8 ? ? ? ? 48 8B 47`

### UpdateSubClass
- found · rva `0x208750` · va `0x7FFB3D668750` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_1801FA930(_QWORD *a1)`
- needle: `4C 8B DC 53 48 81 EC ? ? ? ? 48 8B 41 10 48 8B D9 8B 50 30 C1 EA 04`

### UpdateTurningInAccuracy
- found · rva `0x829E20` · va `0x7FFB3DC89E20` · resolve `REL32_1` · extra `0x0`
- prototype: `float *__fastcall sub_1807AFDA0(float *a1)`
- needle: `E8 ? ? ? ? F3 0F 10 87 ? ? ? ? 44 0F 2F C8`

### utl_vector_push
- found · rva `0x122FB00` · va `0x7FFB3E68FB00` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 4C 8B D0 45 8B 4A 10`

### ValidateDirectChallengeCode
- found · rva `0xFFC340` · va `0x7FFB3E45C340` · resolve `NONE` · extra `0x0`
- needle: `40 53 57 48 83 EC 48 49 8B F8`

### ValidateInput
- found · rva `0xCFA9B0` · va `0x7FFB3E15A9B0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 55 57 41 56 48 8D 6C 24 C9 48 81 EC B0 00 00 00 8B 01 48 8B F9 81 4A 10 00 02 00 00 45 0F B6 F0 8B 4A 10 48 8B DA 89 42 60 0F BA`

### view_matrix
- found · rva `0x2565A20` · va `0x7FFB3F9C5A20` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8D 0D ?? ?? ?? ?? 48 C1 E0 06`

### ViewModelHideZoomed
- found · rva `0x819D80` · va `0x7FFB3DC79D80` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1807DA7F0(__int64 a1, __int64 a2, __int64 **a3)`
- needle: `40 55 53 56 57 48 8B EC 48 83 EC 58 48 8D 05 ? ? ? ? 4C 89 A4 24 80 00 00 00 49 8B F0 48 8B DA 48 8B F9 4C 3B C0 75 39 48 83 BA 40 01 00 00 00 75 2F 44 8B 05 ? ? ? ? 65 48 8B 04 25 58 00 00 00 B9 68 00 00 00 4A 8B 04 C0 8B 04 01 39 05 ? ? ? ? 0F 8F ? ? ? ? 48 8B 35 ? ? ? ? 4C 89 B4 24 98 00 00 00`

### WalkMove
- found · rva `0x8EAB60` · va `0x7FFB3DD4AB60` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 89 70 18 48 89 78 20 55 41 54 41 55 41 56 41 57 48 8D A8 ?? ?? ?? ??`
- evidence: n=1 @0x8EAB60: xref trace string "PreWalkMove" @0x181C0ED30; per-slice clamp (len²>bound² -> scale xyz) INLINED at 0x8EB125 (appendix GroundSliceClamp)

### weapon_calculate_spread
- found · rva `0x11E1845B` · va `0x7FFB4F27845B` · resolve `REL32_1` · extra `0x0`
- needle: `28 F3 44 0F 11 44 24 20 E8 ?? ?? ?? ?? 48 8D 85 B0 00 00 00`

### weapon_get_model_path
- found · rva `0x118D320` · va `0x7FFB3E5ED320` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 56 48 83 EC 20 48 8B 1D ?? ?? ?? ??`

### weapon_get_recoil_offset
- found · rva `0x7CFB40` · va `0x7FFB3DC2FB40` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 48 8D 44 24 3C`

### weapon_get_viewmodel
- found · rva `0xB06A80` · va `0x7FFB3DF66A80` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 48 8B D9 E8 ?? ?? ?? ?? 48 83 BB 88 03 00 00 00`

### weapon_recoil_data
- found · rva `0x2215848` · va `0x7FFB3F675848` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8D 0D ?? ?? ?? ?? 48 8D 84 24 ?? ?? ?? ?? 41 B8 01 00 00 00`

### weapon_set_mesh_group_mask
- found · rva `0xAC4760` · va `0x7FFB3DF24760` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ?? 48 89 74 24 ?? 57 48 83 EC ?? 48 8D 99 ?? ?? ?? ?? 48 8B 71`

### weapon_update_accuracy
- found · rva `0x828D20` · va `0x7FFB3DC88D20` · resolve `NONE` · extra `0x0`
- needle: `40 57 41 56 48 83 EC 68 48 8B F9 E8 ?? ?? ?? ?? 4C 8B F0 48 85 C0`

### WeaponGetEntityIndex
- found · rva `0x15DC1A0` · va `0x7FFB3EA3C1A0` · resolve `REL32_1` · extra `0x0`
- prototype: `int __fastcall sub_1803A7220(__int64 a1)`
- needle: `E8 ? ? ? ? 44 8B 85 A0 01 00 00 48 8D 15 ? ? ? ? 4C 8B CF 48 8D 4D 28`
- evidence: Tightened: 2→1

### WeaponGetModelPath
- found · rva `0x118D320` · va `0x7FFB3E5ED320` · resolve `NONE` · extra `0x0`
- aliases: weapon_get_model_path
- prototype: `const char *__fastcall sub_1810F5690(__int64 a1)`
- needle: `48 89 5C 24 10 56 48 83 EC 20 48 8B 1D ? ? ? ?`

### WeaponGetViewModel
- found · rva `0xB06A80` · va `0x7FFB3DF66A80` · resolve `NONE` · extra `0x0`
- aliases: weapon_get_viewmodel
- prototype: `void __fastcall sub_180AABFB0(__int64 a1)`
- needle: `40 53 48 83 EC 20 48 8B D9 E8 ? ? ? ? 48 83 BB 88 03 00 00 00`

### WeaponUpdateAccuracy
- found · rva `0x828D20` · va `0x7FFB3DC88D20` · resolve `NONE` · extra `0x0`
- aliases: weapon_update_accuracy
- prototype: `char __fastcall sub_1807E97B0(__int64 a1)`
- needle: `40 57 41 56 48 83 EC 68 48 8B F9 E8 ? ? ? ? 4C 8B F0 48 85 C0`

### WeaponUpdateCompositeMaterial
- found · rva `0x14E4250` · va `0x7FFB3E944250` · resolve `NONE` · extra `0x0`
- aliases: UpdateComposite, weapon_update_composite_material
- prototype: `void __fastcall sub_181421A50(__int64 a1, char a2)`
- needle: `48 89 5C 24 10 48 89 6C 24 18 48 89 74 24 20 57 41 56 41 57 48 83 EC 20 44 0F B6 F2 48 8B F9`

### WeaponUpdateMesh
- found · rva `0xFFFFFFFF83A638D8` · va `0x7FFAC0EC38D8` · resolve `REL32_1` · extra `0x0`
- prototype: `void __fastcall sub_181424D60(__int64 a1, char a2)`
- needle: `48 83 EC 58 83 F9 01 0F 85 C1 01 00 00 48 89 5C 24 ??`

### WeaponUpdateSkin
- found · rva `0xE5DDE0` · va `0x7FFB3E2BDDE0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ?? 48 89 7C 24 ?? 55 48 8B EC 48 83 EC 30 E8 49 F9 FF FF 48 8D 05 ?? B5 FF FF`

### WriteSubtick
- found · rva `0xCFA9B0` · va `0x7FFB3E15A9B0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 55 57 41 56 48 8D 6C 24 C9`

### WriteSubtickFromEntry
- found · rva `0xCFA9B0` · va `0x7FFB3E15A9B0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 55 57 41 56 48 8D 6C 24 ? 48 81 EC B0 00 00 00 8B 01 48 8B F9 81 4A 10 00 02`

## engine2.dll (65)

### CCommand_Tokenize
- found · rva `0x4063C0` · va `0x7FFB6CAC63C0` · resolve `NONE` · extra `0x0`
- needle: `48 89 6C 24 20 4C 89 44 24 18 56 57 41 54 41 56 41 57 48 83 EC 70 48 8B F2 49 8B E8 8B 51 08 4C`

### CGameClient_ClientCommand
- found · rva `0xA1D90` · va `0x7FFB6C761D90` · resolve `NONE` · extra `0x0`
- prototype: `char sub_1800A1240(__int64 a1, int a2, __int64 a3, ...)`
- needle: `48 8B C4 4C 89 40 18 4C 89 48 20 55 53 57 48 8D 68 A1 48 81 EC C0 00 00 00 33 FF 48 63 DA 48 39`

### CGameEventSystem_PostEventAbstract
- found · rva `0x217710` · va `0x7FFB6C8D7710` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180215830(_BYTE *a1, unsigned int a2, char a3, int a4, __int64 *a5, __int64 a6, __int64 a7, __int64 a8, char a9)`
- needle: `48 89 5C 24 10 48 89 74 24 18 48 89 7C 24 20 55 41 54 41 55 41 56 41 57 48 8D 6C 24 F1 48 81 EC A0 00 00 00 4C 8B 65 67 4C 8B F1`

### CHLTVClient_ExecuteStringCommand
- found · rva `0x1213F0` · va `0x7FFB6C7E13F0` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180120D70(__int64 a1, __int64 a2)`
- needle: `40 53 56 48 81 EC 48 07 00 00 48 8B F1 48 8B DA 48 8B 4A 48 48 83 E1 FC 48 83 79 18 0F 76 03 48`

### CHLTVClient_SendSnapshot
- found · rva `0x1224D0` · va `0x7FFB6C7E24D0` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_1801215C0(__int64 a1, __int64 a2)`
- needle: `48 89 54 24 10 48 89 4C 24 08 55 53 56 57 41 56 41 57 48 8D 6C 24 ? 48 81 EC ? ? ? ? 48 8D 05 ? ? ? ? 48 C7 45 ? 7A 02 00 00`

### CHLTVClient_SetSignonState
- found · rva `0x60310` · va `0x7FFB6C720310` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180123630(__int64 a1, int a2, __int64 a3, int a4)`
- needle: `44 89 44 24 18 89 54 24 10 55 53 56 57 41 55 41 56 41 57 48 8D 6C 24 D9 48 81 EC ? ? ? ? 44 8B B1 30 02 00 00 33 DB`

### CHostStateMgr_HostStateRequest_Start
- found · rva `0x21ABF0` · va `0x7FFB6C8DABF0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180218DF0(__int64 a1, __int64 a2)`
- needle: `40 53 48 83 EC 40 8B 01 48 8B D9 C6 41 18 01 83 F8 02 74 07 83 F8 04 75 21 EB 0D 8B 49 20 83 E9 06 74 17 83 F9 01 74 12`

### CInputService_ProcessConVar
- found · rva `0x1C5E40` · va `0x7FFB6C885E40` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_1801C30B0(__int64 a1, __int64 a2)`
- needle: `48 89 5C 24 08 48 89 74 24 10 48 89 7C 24 18 55 41 54 41 55 41 56 41 57 48 8D AC 24 40 F3 FF FF 48 81 EC C0 0D 00 00`

### ClientSidePredict
- found · rva `0x655E0` · va `0x7FFB6C7255E0` · resolve `NONE` · extra `0x0`
- needle: `40 55 41 56 48 83 EC 68 80 B9 00 01 00 00 00 8B EA 4C 8B F1`
- evidence: ============================================================================
- evidence: engine2.dll
- evidence: ============================================================================

### CNetworkGameClient_InternalProcessPacketEntities
- found · rva `0x47960` · va `0x7FFB6C707960` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180047CB0(__int64 a1, __int64 a2)`
- needle: `40 55 56 41 56 41 57 48 8D AC 24 ? ? ? ? 48 81 EC ? ? ? ? 65 48 8B 04 25 58 00 00 00 48 8B F1`

### CNetworkGameClient_ProcessServerInfo
- found · rva `0x6A280` · va `0x7FFB6C72A280` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_18006B120(__int64 a1, __int64 a2)`
- needle: `48 89 5C 24 08 57 48 83 EC ? 48 8B FA 48 8B D9 8B 0D ? ? ? ? BA 02 00 00 00 FF 15 ? ? ? ? 84 C0 74 18 8B 0D ? ? ? ?`

### CNetworkGameClient_ProcessTick
- found · rva `0x69CD0` · va `0x7FFB6C729CD0` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_18006AAF0(__int64 a1, __int64 a2)`
- needle: `48 89 5C 24 20 55 57 41 57 48 81 EC F0 00 00 00 8B 7A 50 45 33 FF 44 38 3D ? ? ? ? 48 8B EA`

### CNetworkGameClientBase_ForceDemoRecordingFullUpdateAfterNextDeltaPacket
- found · rva `0x28840` · va `0x7FFB6C6E8840` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_1800292B0(__int64 a1, const char *a2)`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 20 48 8B 1D ? ? ? ? 48 8B FA 48 8B F1 48 85 DB`

### CNetworkStringTableContainer_CreateStringTable
- found · rva `0x10CC00` · va `0x7FFB6C7CCC00` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18010C690(__int64 a1, const char *a2, __int64 a3)`
- needle: `40 53 41 56 48 83 EC 48 4C 8B F2 48 8B D9 48 8B 12 48 85 D2 0F 84 ? ? ? ? 80 79 34 00`

### CNetworkStringTableContainer_WriteUpdateMessageAtTick
- found · rva `0x10D850` · va `0x7FFB6C7CD850` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18010D310(__int64 a1, __int64 a2, int a3, int a4, int a5)`
- needle: `44 89 4C 24 20 44 89 44 24 18 48 89 4C 24 08 55 53 56 57 41 54 41 55 41 57 48 8D 6C 24 F0`

### Connect
- found · rva `0x7EDD0` · va `0x7FFB6C73EDD0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? 44 89 81`

### CreateResourceManifest
- found · rva `0x1B2270` · va `0x7FFB6C872270` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 48 89 74 24 20 57 41 54 41 55 41 56 41 57 48 83 EC 70 48 83 79 58 00 45 0F B6 F1 49 8B D8 8B F2 48 8B F9`

### CRenderingWorldSession_OnLoopActivate
- found · rva `0x23F502` · va `0x7FFB6C8FF502` · resolve `NONE` · extra `0x0`
- needle: `48 8D 0D ? ? ? ? 33 ? FF 50`

### CServerSideClient_ExecuteStringCommand
- found · rva `0xBE890` · va `0x7FFB6C77E890` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1800BE120(__int64 a1, __int64 a2)`
- needle: `40 55 53 56 48 8D AC 24 50 FA FF FF 48 81 EC B0 06 00 00 48 8B D9 48 8B F2 48 8B 4A 48`

### CServerSideClient_ProcessServerInfo
- found · rva `0x84810` · va `0x7FFB6C744810` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180084B00(__int64 a1, __int64 a2)`
- needle: `48 89 5C 24 20 55 56 57 41 55 41 57`

### Cvar_RegisterConCommand
- found · rva `0x405F20` · va `0x7FFB6CAC5F20` · resolve `NONE` · extra `0x0`
- prototype: `_QWORD *__fastcall sub_1803FD270(_QWORD *a1, __int64 a2, __int128 *a3, __int64 a4, __int64 a5, __int128 *a6)`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57 48 83 EC 60 44 8B 15 ? ? ? ? 48 8B D9 65 48`

### Cvar_RegisterConVar
- found · rva `0x404C60` · va `0x7FFB6CAC4C60` · resolve `NONE` · extra `0x0`
- prototype: `__int128 *__fastcall sub_1803FC080(_QWORD *a1, __int64 a2, __int64 a3, __int64 a4, __int128 *a5)`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 54 41 56 41 57 48 81 EC D0 00 00`

### Cvar_RevertFlaggedCvars_OnSvCheatsChange
- found · rva `0x9CE70` · va `0x7FFB6C75CE70` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_18009C1F0(__int64 a1, __int64 a2, _BYTE *a3, char *a4)`
- needle: `40 53 48 83 EC 20 48 8B 41 08 48 8B D9 8B 50 30 48 C1 EA 0C F6 C2 01 0F 85`

### DestroyResourceManifest
- found · rva `0x1B2940` · va `0x7FFB6C872940` · resolve `NONE` · extra `0x0`
- needle: `48 85 D2 74 4D 53 48 83 EC 20 48 8B 8A A0 00 00 00 48 8B DA 48 85 C9 74`

### DisablePvsAccessor
- found · rva `0x23F502` · va `0x7FFB6C8FF502` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18023D2A0(_DWORD *a1, __int64 a2, int a3, char a4)`
- needle: `48 8D 0D ? ? ? ? 33 D2 FF 50`

### engine_client_cmd
- found · rva `0x342C30` · va `0x7FFB6CA02C30` · resolve `NONE` · extra `0x0`
- aliases: EngineClientCmd
- needle: `48 8B C4 48 89 58 08 48 89 68 10 48 89 70 18 57 41 56 41 57 48 81 EC D0 00 00 00 0F 29 70 D8`

### Engine_Disconnect_main
- found · rva `0x1D4490` · va `0x7FFB6C894490` · resolve `NONE` · extra `0x0`
- prototype: `__int64 *sub_1801D1510()`
- needle: `48 89 5C 24 20 55 57 41 54 48 8B EC 48 83 EC 70 45 33 E4 48 C7 05`

### Engine_GetLevelName
- found · rva `0x75FC0` · va `0x7FFB6C735FC0` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? E8 ? ? ? ? 84 C0 74 ? 48 8D 05 ? ? ? ? 48 83 C4 ? C3 48 8B 0D ? ? ? ? 48 85 C9 74 ? 83 B9 ? ? ? ? ? 7C ? 48 8B 89 ? ? ? ? 48 8D 05 ? ? ? ? 48 85 C9 48 0F 45 C1 48 83 C4 ? C3 48 8D 05 ? ? ? ? 48 83 C4 ? C3 ? ? ? ? ? ? ? ? ? ? ? ? 48 83 EC`

### Engine_GetLevelNameShort
- found · rva `0x14039B` · va `0x7FFB6C80039B` · resolve `NONE` · extra `0x0`
- needle: `48 8D 15 ? ? ? ? 89 5F 30 48 8B CD FF 15 ? ? ? ?`

### Engine_HLTVClient_ExecuteStringCommand
- found · rva `0x1213F0` · va `0x7FFB6C7E13F0` · resolve `NONE` · extra `0x0`
- needle: `40 53 56 48 81 EC 48 07 00 00 48 8B F1 48 8B DA 48 8B 4A 48 48 83 E1 FC 48 83 79 18 0F 76 03 48`

### Engine_HostStateMgr_QueueNewRequest
- found · rva `0x21CDB0` · va `0x7FFB6C8DCDB0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18021AFC0(__int64 a1, __int64 a2)`
- needle: `48 89 6C 24 18 48 89 7C 24 20 41 56 48 83 EC 30 48 8B EA 48 8B F9 8B 0D ? ? ? ? BA 02 00 00`

### Engine_IsConnected
- found · rva `0x75F20` · va `0x7FFB6C735F20` · resolve `NONE` · extra `0x0`
- needle: `48 8B 05 ? ? ? ? 48 85 C0 74 ? 83 B8 ? ? ? ? ? 0F 9D C0`

### Engine_LoadGameInfo
- found · rva `0x191C92` · va `0x7FFB6C851C92` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_18018D760(__int64 a1, const char *a2)`
- needle: `4C 8B C0 48 8D 0D ? ? ? ? 48 8B D6 FF 15 ? ? ? ? CC`

### Engine_MountAddon
- found · rva `0x196DF0` · va `0x7FFB6C856DF0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180193270(__int64 a1, const char *a2, char a3)`
- needle: `48 85 D2 0F 84 ? ? ? ? 48 8B C4 44 88 40 18 55 57 41 ? 41 57 48 8D A8 ? ? ? ? 48 81 EC`

### Engine_NetTimeoutDisconnect
- found · rva `0x68840` · va `0x7FFB6C728840` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180069780(__int64 a1, unsigned int a2, __int64 a3)`
- needle: `48 8B C4 55 48 81 EC ? ? ? ? 48 89 58 F0`

### Engine_NetworkGameClient_Connect
- found · rva `0x7EDD0` · va `0x7FFB6C73EDD0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_18007F400(__int64 a1, int a2, unsigned int a3, __int64 a4, unsigned int a5, char a6)`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57 48 83 EC 40 44 89 81 3C 02 00 00 49 8B E9 44 8B`

### Engine_NetworkGameClient_SetSignonState
- found · rva `0x60310` · va `0x7FFB6C720310` · resolve `NONE` · extra `0x0`
- prototype: `char __fastcall sub_180060F80(__int64 a1, unsigned int a2, unsigned int a3, __int64 a4)`
- needle: `44 89 44 24 18 89 54 24 10 55 53`

### Engine_RegisterConCommand
- found · rva `0x405F20` · va `0x7FFB6CAC5F20` · resolve `NONE` · extra `0x0`
- prototype: `_QWORD *__fastcall sub_1803FD270(_QWORD *a1, __int64 a2, __int128 *a3, __int64 a4, __int64 a5, __int128 *a6)`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57 48 83 EC 60 44 8B 15`

### Engine_RegisterConVar
- found · rva `0x404C60` · va `0x7FFB6CAC4C60` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 54 41 56 41 57 48 81 EC D0 00 00`

### Engine_RunCommand
- found · rva `0x758D0` · va `0x7FFB6C7358D0` · resolve `NONE` · extra `0x0`
- aliases: engine_client_cmd
- prototype: `void __fastcall Engine_RunCommand(__int64 a1, unsigned int channel, const char *command, char flags, __int64 a5, __int64 a6)`
- needle: `48 8B C4 48 89 58 ? 48 89 68 ? 48 89 70 ? 57 41 56 41 57 48 81 EC ? ? ? ? 0F 29 70 ? 41 0F B6 E9`

### frame_input_ring_base
- found · rva `0x91D200` · va `0x7FFB6CFDD200` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8D 05 ?? ?? ?? ?? 0F 10 04 C8`

### frame_input_ring_idx
- found · rva `0x91CEEC` · va `0x7FFB6CFDCEEC` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 63 15 ?? ?? ?? ?? 83 FA 0A 7D 61`

### get_net_channel
- found · rva `0x760A0` · va `0x7FFB6C7360A0` · resolve `NONE` · extra `0x0`
- needle: `4C 8B 05 ?? ?? ?? ?? 4D 85 C0 74 10`

### GetAspectRatio
- found · rva `0x76490` · va `0x7FFB6C736490` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? 48 8D 0D ? ? ? ? E8 ? ? ? ? 0F 57 C9`
- evidence: ENGINE2.DLL

### GetFreeClient
- found · rva `0xAFF50` · va `0x7FFB6C76FF50` · resolve `NONE` · extra `0x0`
- needle: `48 89 54 24 ? 53 56 57 41 56 48 83 EC`

### GetLevelName
- found · rva `0x75FC0` · va `0x7FFB6C735FC0` · resolve `NONE` · extra `0x0`
- prototype: `const char *sub_180075B50()`
- needle: `48 83 EC 28 E8 ? ? ? ? 84 C0 74 0C 48 8D ? ? ? ? ? 48 83 C4 28 C3 48 8B ? ? ? ? ? 48 85 C9 74 23 83 B9 30 02 00 00 02 7C 1A 48 8B 89 10 02 00 00 48 8D ? ? ? ? ? 48 85 C9 48 0F 45 C1 48 83 C4 28 C3 48 8D ? ? ? ? ? 48 83 C4 28 C3`
- evidence: --- Andromeda-CS2-Base additions (engine2.dll, verified 07/11/2026) -------

### GetLevelNameShort
- found · rva `0x76020` · va `0x7FFB6C736020` · resolve `NONE` · extra `0x0`
- prototype: `const char *sub_180075BB0()`
- needle: `48 83 EC 28 E8 ? ? ? ? 84 C0 74 0C 48 8D ? ? ? ? ? 48 83 C4 28 C3 48 8B ? ? ? ? ? 48 85 C9 74 23 83 B9 30 02 00 00 02 7C 1A 48 8B 89 18 02 00 00 48 8D ? ? ? ? ? 48 85 C9 48 0F 45 C1 48 83 C4 28 C3 48 8D ? ? ? ? ? 48 83 C4 28 C3`

### GetScreenAspectRatio
- found · rva `0x76490` · va `0x7FFB6C736490` · resolve `NONE` · extra `0x0`
- prototype: `float __fastcall sub_1800769D0(__int64 a1, int a2, int a3)`
- needle: `48 83 EC 28 48 8D 0D ? ? ? ? E8 ? ? ? ? 0F 57 C9`

### Host_FilterTime
- found · rva `0x212BC0` · va `0x7FFB6C8D2BC0` · resolve `NONE` · extra `0x0`
- prototype: `bool __fastcall sub_180210BF0(__int64 a1, float *a2)`
- needle: `48 89 5C 24 10 48 89 74 24 18 48 89 4C 24 08 57 48 81 EC A0 00 00 00 48 8B BC 24 D0 00 00 00`

### HostStateRequest
- found · rva `0x21CC10` · va `0x7FFB6C8DCC10` · resolve `NONE` · extra `0x0`
- needle: `48 89 74 24 ? 57 48 83 EC ? 33 F6 48 8B FA 48 39 35`

### IsHearingClient
- found · rva `0xBD4D0` · va `0x7FFB6C77D4D0` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 48 8B D9 3B 51`

### IsInGame
- found · rva `0x75EF0` · va `0x7FFB6C735EF0` · resolve `NONE` · extra `0x0`
- prototype: `bool sub_180076450()`
- needle: `48 8B 05 ? ? ? ? 48 85 C0 74 ? 80 B8 ? ? ? ? 00 75 ? 83 B8 ? ? ? ? ? 7C`

### IsManifestLoaded
- found · rva `0x1B2C50` · va `0x7FFB6C872C50` · resolve `NONE` · extra `0x0`
- needle: `48 85 D2 74 0C 48 83 BA A0 00 00 00 00 0F 94 C0 C3 B0 01 C3`

### pBuildNumber
- found · rva `0x61D1E8` · va `0x7FFB6CCDD1E8` · resolve `RIPREL_2` · extra `0x0`
- needle: `89 05 ? ? ? ? 48 8D 0D ? ? ? ? FF 15 ? ? ? ? 48 8B 0D`

### pNetworkGameClient
- found · rva `0x91B1C0` · va `0x7FFB6CFDB1C0` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 89 3D ? ? ? ? FF 87`

### pPVSManager
- found · rva `0x6238A0` · va `0x7FFB6CCE38A0` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8D 0D ? ? ? ? 33 D2 FF 50`

### PrecacheEntities
- found · rva `0x1B1D70` · va `0x7FFB6C871D70` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57 48 81 EC F0 00 00 00 48 83 79 58 00 49 8B F1 41 8B F8 8B EA 48 8B D9 74 ?? 45 85 C0 74`

### pWindowHeight
- found · rva `0x91F544` · va `0x7FFB6CFDF544` · resolve `RIPREL_2` · extra `0x0`
- needle: `8B 05 ? ? ? ? 89 03`

### pWindowWidth
- found · rva `0x91F540` · va `0x7FFB6CFDF540` · resolve `RIPREL_2` · extra `0x0`
- needle: `8B 05 ? ? ? ? 89 07`

### ReplyConnection
- found · rva `0xA5420` · va `0x7FFB6C765420` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 55 41 55 41 56`

### RunPrediction
- found · rva `0x655E0` · va `0x7FFB6C7255E0` · resolve `NONE` · extra `0x0`
- aliases: func_t
- prototype: `void __fastcall sub_180066490(__int64 a1, unsigned int a2)`
- needle: `40 55 41 56 48 83 EC ? 80 B9`

### SendMovePacket
- found · rva `0x642D0` · va `0x7FFB6C7242D0` · resolve `NONE` · extra `0x0`
- needle: `40 55 53 41 56 48 8D 6C 24 F0 48 81 EC 10 01 00 00 4C 8B F1 C7 44 24 20 FF FF FF FF 33 C0`

### set_info
- found · rva `0xAF30` · va `0x7FFB6C6CAF30` · resolve `NONE` · extra `0x0`
- aliases: SetInfo
- needle: `48 83 EC 58 80 64 24 38 F8 48 8D 05 ? ? ? ? 48 89 44 24 30 4C 8D 0D ? ? ? ? 0F 57 C0 48 8D 44 24 40 0F 11 44 24 40 4C 8D 44 24 30 48 89 44 24 28 0F 28 44 24 30 48 8D 15 ? ? ? ? 48 8D 0D ? ? ? ? 48 C7 44 24 20 00 00 00 10 66 0F 7F 44 24 30`

### set_postprocess_vec
- found · rva `0x246B20` · va `0x7FFB6C906B20` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 44 0F 28 94 24`

### SetSettingString
- found · rva `0xF2490` · va `0x7FFB6C7B2490` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 81 EC 50 01 00 00 48 8B DA 49 8B F8 48 8B CB 48 8D 15`

## filesystem_stdio.dll (3)

### AddSearchPath
- found · rva `0x53740` · va `0x7FFB6DB73740` · resolve `NONE` · extra `0x0`
- prototype: `void*(__fastcall*)(void* fs, const char* path, const char* pathID, int addType, int priority, int flags)`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 56 48 83 EC 40 8B 44 24 78 41 8B F9 8B 5C 24 70 49 8B F0 89 44 24 30 48 8B EA`

### filesystem_close
- found · rva `0x1029DB3E` · va `0x7FFB7DDBDB3E` · resolve `REL32_1` · extra `0x0`
- needle: `48 89 54 24 10 53 55 57 48 81 EC A0 00 00 00 48 8D 05 ?? ?? ?? ?? 48 C7 44 24 48 94 0D 00 00 48 89 44 24 40 4C 8D 44 24`

### service_read
- found · rva `0x1AECA0` · va `0x7FFB6DCCECA0` · resolve `RIPREL_7` · extra `0x0`
- needle: `00 48 89 07 48 8D 05 ?? ?? ?? ?? 48 89 87 E0 00 00 00`

## inputsystem.dll (4)

### CInputSystem_AttachToWindow
- found · rva `0x39E0` · va `0x7FFB72A339E0` · resolve `NONE` · extra `0x0`
- prototype: `int __fastcall sub_1800039F0(__int64 a1, HWND a2)`
- needle: `48 89 5C 24 20 55 48 83 EC 20 48 63 41 30 48 8B EA 33 D2 48 8B D9 85 C0 7E 20 4C 8B C0 8B CA`
- evidence: ============================================================================
- evidence: inputsystem.dll
- evidence: ============================================================================

### pInputSystem
- found · rva `0x46BC0` · va `0x7FFB72A76BC0` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 89 05 ? ? ? ? 33 C0`

### pInputSystemSvc
- found · rva `0x46BC0` · va `0x7FFB72A76BC0` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8D 05 ? ? ? ? C3 CC CC CC CC CC CC CC CC 40 53 48 83 EC 20 33 DB`

### SDL_EventHandler
- found · rva `0x4EF1` · va `0x7FFB72A34EF1` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall SDL_EventHandler(__int64 a1, SDL_Event* event)`
- needle: `53 48 81 EC ? ? ? ? 8B 02 48 8B DA 2D 00 04 00 00`

## materialsystem2.dll (12)

### CMaterial2_GetMode
- found · rva `0xB8D0` · va `0x7FFB6BC4B8D0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18000BD40(__int64 a1, unsigned int *a2)`
- needle: `48 89 5C 24 18 57 48 83 EC 30 8B 02 48 8B D9 39 05 ? ? ? ? 48 8B 0D ? ? ? ? 48 89 74 24`
- evidence: ============================================================================
- evidence: materialsystem2.dll
- evidence: ============================================================================

### CMaterial2_GetVertexShaderInputSignature
- found · rva `0xC450` · va `0x7FFB6BC4C450` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 56 48 83 ?? 30 4C 8B 1D ?? ?? ?? ?? 4C 8B F1 41 F6 83 30`

### CMaterial2_LoadShadersAndSetupModes
- found · rva `0xFD00` · va `0x7FFB6BC4FD00` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18000FA20(__int64 a1, __int64 a2, unsigned int a3)`
- needle: `44 89 44 24 18 48 89 54 24 10 53 56 41 55 48 81 EC 90 00 00 00 4C 8B E9`

### CMaterialLayer_ApplyMaterialVarsForBatch
- found · rva `0x17B10` · va `0x7FFB6BC57B10` · resolve `NONE` · extra `0x0`
- needle: `4C 89 4C 24 20 4C 89 44 24 18 48 89 54 24 10 53 55 56 57 41 56 48 81 EC A0 00 00 00`

### CMaterialLayer_BuildPassCommandData
- found · rva `0x17F50` · va `0x7FFB6BC57F50` · resolve `NONE` · extra `0x0`
- prototype: `int __fastcall sub_180018F80(__int64 a1, int a2, __int64 a3)`
- needle: `89 54 24 10 55 53 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 58 FE FF FF 48 81 EC A8 02 00 00`

### CMaterialSystem2_CreateMaterial
- found · rva `0x3ABF0` · va `0x7FFB6BC7ABF0` · resolve `NONE` · extra `0x0`
- aliases: CreateMaterial
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 56 48 81 EC 10 01 00 00 48 8B 05 ? ? ? ? 4C 8B F2`

### CMaterialSystem2_DynamicShaderCompile_ReloadAndSync
- found · rva `0x38290` · va `0x7FFB6BC78290` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180038800(__int64 a1)`
- needle: `48 8B C4 41 56 48 81 EC ? ? ? ? F6 81 ? ? ? ? 01 4C 8B F1 0F 84 ? ? ? ? 8B 0D`

### CMaterialSystem2_FrameUpdate
- found · rva `0x3A580` · va `0x7FFB6BC7A580` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_18003A770(__int64 *a1)`
- needle: `4C 8B DC 53 41 55 48 83 EC ? 49 89 6B 10 48 8D 05 ? ? ? ? 49 89 43 98 4D 8D 43 B8 49 C7 43 A0 ? ? ? ?`

### CVfxProgramData_FindOrCreateStaticComboData_CacheGate
- found · rva `0xAD440` · va `0x7FFB6BCED440` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1800AE950(__int64 a1, unsigned __int64 a2, __int64 a3, int a4, __int64 a5, int a6, char a7)`
- needle: `4C 89 44 24 18 48 89 54 24 10 48 89 4C 24 08 55 41 55 41 57 48 83 EC 60 48 8B E9`

### FindParameter
- found · rva `0x117B0` · va `0x7FFB6BC517B0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180011E30(__int64 a1, __int64 a2)`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC 20 48 8B 59 20 48`

### prepare_scene_material
- found · rva `0x11560` · va `0x7FFB6BC51560` · resolve `NONE` · extra `0x0`
- aliases: PrepareSceneMaterial
- needle: `48 89 5C 24 08 48 89 74 24 10 57 48 83 EC 30 48 8B 59 ? 48 8B F2 48 63 79 ? 48 C1 E7 06`

### UpdateParameter
- found · rva `0x11C40` · va `0x7FFB6BC51C40` · resolve `NONE` · extra `0x0`
- prototype: `_QWORD *__fastcall sub_180012370(__int64 a1)`
- needle: `48 89 7C 24 ? 41 56 48 83 EC ? 8B 81`
- evidence: (PrepareSceneMaterial duplicate removed — use prepare_scene_material)

## networksystem.dll (7)

### CNetChan_ProcessMessages
- found · rva `0xC0EB0` · va `0x7FFB69990EB0` · resolve `NONE` · extra `0x0`
- needle: `40 55 53 56 57 41 54 41 55 41 56 41 57 48 8D 6C 24 E1 48 81 EC D8 00 00 00 48 8B F9`
- evidence: ============================================================================
- evidence: networksystem.dll
- evidence: ============================================================================

### CNetChan_SendNetMessage
- found · rva `0xC3630` · va `0x7FFB69993630` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 56 57 41 56 48 83 EC 40 41 0F B6 F0`

### CNetworkSystem_Init
- found · rva `0xF5080` · va `0x7FFB699C5080` · resolve `NONE` · extra `0x0`
- needle: `40 55 53 57 41 54 41 55 41 57 48 8D AC 24 98 FC FF FF 48 81 EC 68 04 00 00 4C 8B E9`

### CNetworkSystem_RegisterNetMessageHandlerAbstract
- found · rva `0xC1CD0` · va `0x7FFB69991CD0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 57 41 56 41 57 48 83 EC 50 4C 8B B4 24 90 00 00 00 41 8B D9`

### NetSystem_CNetChan_ProcessMessages
- found · rva `0xBFEB0` · va `0x7FFB6998FEB0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 44 88 40 18 48 89 50 10 55 53 48 8D A8 18 FF FF FF 48 81 EC D8 01 00 00`

### NetSystem_CNetChan_SendNetMessage
- found · rva `0xC3630` · va `0x7FFB69993630` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 56 57 41 56 48 83 EC 40 41 0F B6 F0 48 8D 99 D8 8F 00 00 4C 8B F2`
- evidence: 14184: body re-anchored n=1 @0xC3630 (local scan; no IDA for this module): published
- evidence: `lea rbx,[rcx+0x8000]` disp moved to 0x8FD8, prologue tail re-verified byte-exact.

### pNetworkSystem
- found · rva `0x416391DE` · va `0x7FFBAAF091DE` · resolve `RIPREL_3` · extra `0x0`
- needle: `40 55 53 57 41 54 41 55 41 57 48 8D AC 24 98 FC FF FF 48 81 EC 68 04 00 00 4C 8B E9 48 8D 0D ?? ?? ?? ??`

## panorama.dll (4)

### CPanoramaUIEngine_RunScript
- found · rva `0xB4510` · va `0x7FFB5B314510` · resolve `NONE` · extra `0x0`
- aliases: Panorama_RunScript
- prototype: `__int64 __fastcall sub_1800B6C50(__int64 a1, __int64 a2, __int64 a3, _QWORD *a4, __int64 a5)`
- needle: `4C 89 4C 24 20 4C 89 44 24 18 48 89 54 24 10 55 53 56 57 41 54 41 56 41 57 48 8D 6C 24 90 48 81 EC 70 01 00 00`
- evidence: ============================================================================
- evidence: panorama.dll
- evidence: ============================================================================

### CUIEngine_DispatchEvent
- found · rva `0xA57A0` · va `0x7FFB5B3057A0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_1800A7B10(int *a1, unsigned __int8 a2, __int64 a3)`
- needle: `48 8B C4 48 89 58 18 88 50 10 55 56 57 41 54 41 55 41 56 41 57 48 8D A8 ? ? ? ? 48 81 EC ? ? ? ? 0F 29 70 B8`

### CUIEngine_RunFrame
- found · rva `0xB6AC0` · va `0x7FFB5B316AC0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1800A95F0(_QWORD *a1)`
- needle: `48 89 5C 24 10 48 89 6C 24 18 56 57 41 54 41 56 41 57 48 81 EC 80 00 00 00 45 33 F6 48 8B F1`

### PanoramaRunScript
- found · rva `0xB3230` · va `0x7FFB5B313230` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 4C 89 4C 24 ? 4C 89 44 24 ? 55 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 ? ? ? ? 48 81 EC 10 02 00 00`

## particles.dll (5)

### CParticleSystemMgr_CreateParticleCollection
- found · rva `0xB2BB0` · va `0x7FFB636E2BB0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1800A0DD0(__int64 a1, const char *a2, __int64 a3, __int64 a4, char a5, int a6, int a7)`
- needle: `4C 8B DC 49 89 5B 10 49 89 6B 18 49 89 73 20 57 41 56 41 57 48 81 EC 80 00 00 00 49 C7 43 B0 ? ? 00 00 48 8D 05 ? ? ? ? 49 89 43 A8`
- evidence: ============================================================================
- evidence: particles.dll
- evidence: ============================================================================

### CParticleSystemMgr_FindParticleSystem
- found · rva `0xB29A0` · va `0x7FFB636E29A0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 *__fastcall sub_1800A0BC0(__int64 a1, __int64 *a2, const char *a3, char a4)`
- needle: `48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57 41 56 41 57 48 81 EC 40 01 00 00 48 8D 05 ? ? ? ? 48 C7 44 24 28 ? ? 00 00 48 89 44 24 20`

### GetParticleManager
- found · rva `0x5FD8D0` · va `0x7FFB63C2D8D0` · resolve `RIPREL_3` · extra `0x0`
- prototype: `__int64 sub_180365360()`
- needle: `48 8B 05 ? ? ? ? C3`

### murmur_hash2
- found · rva `0x35650` · va `0x7FFB63665650` · resolve `NONE` · extra `0x0`
- aliases: oFindKeyVar
- needle: `48 89 5C 24 ? 57 48 81 EC ? ? ? ? 33 C0 8B DA`

### SetMaterialShaderType
- found · rva `0xADFF0` · va `0x7FFB636DDFF0` · resolve `NONE` · extra `0x0`
- aliases: oSetMaterialShaderType
- prototype: `void __fastcall sub_18009D8D0(__int64 a1, int *a2)`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 56 57 41 54 41 56 41 57 48 81 EC ? ? ? ? 4C 63 32`

## rendersystemdx11.dll (2)

### cmd_interpreter
- found · rva `0x5EC80` · va `0x7FFB6C25EC80` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 41 83 BD C0 00 00 00 00`

### GetResourceView
- found · rva `0x18AD0` · va `0x7FFB6C218AD0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 74 24 18 48 89 7C 24 20 48 89 4C 24 08 55 41 54 41 55 41 56 41 57 48 8D 6C 24 E0 48 81 EC 20 01 00 00 33 FF 4D 0F BE F8 89 7D 50 45 0F B6 E1 4C 8B 2D B3 0A`
- evidence: ============================================================================
- evidence: rendersystemdx11.dll
- evidence: ============================================================================

## resourcesystem.dll (3)

### CreateInterface_ResourceSystem
- found · rva `0x46F70` · va `0x7FFB71BF6F70` · resolve `NONE` · extra `0x0`
- needle: `4C 8B 0D ? ? ? ? 4C 8B D2 4C 8B D9`

### resource_system_load
- found · rva `0x16980` · va `0x7FFB71BC6980` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ?? 48 89 6C 24 ?? 48 89 74 24 ?? 57 48 83 EC ?? 48 8B 01`

### resource_system_precache
- found · rva `0x16B20` · va `0x7FFB71BC6B20` · resolve `NONE` · extra `0x0`
- needle: `40 53 55 57 48 81 EC 80 00 00 00`

## scenesystem.dll (32)

### AllocateAttributeList
- found · rva `0xD3B20` · va `0x7FFB63F83B20` · resolve `NONE` · extra `0x0`
- needle: `40 55 48 83 EC ? 48 83 BA`
- evidence: ============================================================================
- evidence: scenesystem.dll
- evidence: ============================================================================

### animatable_scene_object_update
- found · rva `0x55A90` · va `0x7FFB63F05A90` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 4C 89 48 20 4C 89 40 18 88 50 10 48 89 48 08 55 48 8D A8 18 F9 FF FF 48 81 EC E0 07 00 00`

### BuildSceneInfoGpu
- found · rva `0x175B00` · va `0x7FFB64025B00` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180170560(__int64 *a1, __int64 a2, ...)`
- needle: `4C 89 4C 24 20 4C 89 44 24 18 48 89 4C 24 08 55 48 8D AC 24 ? ? FF FF B8 ? ? ? ? E8 ? ? ? ? 48 2B E0 48 8B 02`

### CAnimatableSceneObjectDescRender
- found · rva `0x578D0` · va `0x7FFB63F078D0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 55 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 A0 FE FF FF 48 81 EC 60 02 00 00 4C 8B E9 48 8B FA 48 8B CA`

### CSceneSkyBoxObject_DrawSkyboxArray
- found · rva `0x154FB0` · va `0x7FFB64004FB0` · resolve `NONE` · extra `0x0`
- needle: `45 85 C9 0F 8E ? ? ? ? 4C 8B DC 55 41 56 49 8D AB 58 FC FF FF 48 81 EC 98 04 00 00`

### CSceneSystem_CreateStaticShape
- found · rva `0xBE870` · va `0x7FFB63F6E870` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 89 48 08 55 41 54 41 56 48 8D 68 D8 48 81 EC 10 01 00 00 4C 8B 65 50 48 8D 4D 80`

### CSceneSystem_DeleteObjectForReal
- found · rva `0xD6350` · va `0x7FFB63F86350` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_1800CFBD0(__int64 a1, __int64 a2)`
- needle: `40 53 56 41 54 48 83 EC ? 0F B6 82 ? ? ? ? 45 33 E4 48 8B DA 48 8B F1 F0 FF 8C 81 ? ? ? ? 48 8B 81 ? ? ? ?`

### CSceneSystem_FrameUpdate
- found · rva `0xE8840` · va `0x7FFB63F98840` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 88 50 10 48 89 48 08 55 53 41 54 41 55 48 8D 68 A1 48 81 EC 98 00 00 00`

### CSceneSystem_InitGfxObjects
- found · rva `0xC07E0` · va `0x7FFB63F707E0` · resolve `NONE` · extra `0x0`
- needle: `40 55 53 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 A8 FE FF FF 48 81 EC 58 02 00 00`

### CSceneSystem_RenderViewLayer_Dispatch
- found · rva `0xF4CE0` · va `0x7FFB63FA4CE0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 89 48 08 55 53 56 57 41 54 41 55 41 56 41 57 48 8D A8 A8 FE FF FF 48 81 EC 18 02 00 00`

### DeleteSceneObject
- found · rva `0xD7250` · va `0x7FFB63F87250` · resolve `NONE` · extra `0x0`
- needle: `48 85 D2 0F 84 ? ? ? ? 48 8B C4 48 89 50`

### draw_scene_object
- found · rva `0x5E4670` · va `0x7FFB64494670` · resolve `RIPREL_3` · extra `0x8`
- aliases: SS_DrawSceneObject, generate_primitives
- needle: `48 8D 05 ? ? ? ? 48 89 07 48 8B 7C 24 48`

### draw_scene_object_array
- found · rva `0x3C5A0` · va `0x7FFB63EEC5A0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 89 50 ?? 48 89 48 ?? 55 53 56 57 41 54 41 55 41 56 41 57 48 8D A8 ?? ?? ?? ?? 48 81 EC ?? ?? ?? ?? 0F 29 70 ??`

### draw_skybox_array
- found · rva `0x154FB0` · va `0x7FFB64004FB0` · resolve `NONE` · extra `0x0`
- needle: `45 85 C9 0F 8E ?? ?? ?? ?? 4C 8B DC`

### DrawAggeregateObject
- found · rva `0x392B0` · va `0x7FFB63EE92B0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 44 89 48 20 48 89 48 08 55 53 48 8D A8 D8 FE FF FF 48 81 EC 18 02 00 00 48 89 70 E8 41 8B D8 48 89 78 E0 8B FA`

### DrawAggregateSceneObject
- found · rva `0x7A540` · va `0x7FFB63F2A540` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 4C 89 40 ? 48 89 50 ? 55 53 41 57`
- evidence: (CreateMaterial duplicate removed — use CMaterialSystem2_CreateMaterial)

### DrawAggregateSceneObjectArray
- found · rva `0x3C5A0` · va `0x7FFB63EEC5A0` · resolve `NONE` · extra `0x0`
- aliases: SS_DrawSceneObjectArray, draw_scene_object_array
- needle: `48 8B C4 48 89 50 ? 48 89 48 ? 55 53 56 57 41 54 41 55 41 56 41 57 48 8D A8 ? ? ? ? 48 81 EC ? ? ? ? 0F 29 70`

### DrawLightScene
- found · rva `0xCC420` · va `0x7FFB63F7C420` · resolve `NONE` · extra `0x0`
- needle: `? ? ? ? F2 0F 10 42 ? F2 0F 11 41 ? 8B 42 ? 89 41 ? F2 0F 10 42 ? F2 0F 11 41 ? 8B 42 ? 89 41 ? 8B 42 ? 89 41 ? 8B 42`
- evidence: --- cspatterns.dev additions (verified 07/06/2026) -----------------------

### DrawObject_legacy
- found · rva `0x55A90` · va `0x7FFB63F05A90` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 4C 89 48 20 4C 89 40 18 88 50 10 48 89 48 08 55 48 8D A8 18 F9 FF FF 48 81 EC E0 07 00 00`

### DrawSkyboxArray
- found · rva `0x154FB0` · va `0x7FFB64004FB0` · resolve `NONE` · extra `0x0`
- aliases: SS_DrawSkyboxArray, draw_skybox_array
- needle: `45 85 C9 0F 8E ? ? ? ? 4C 8B DC 55`

### GeneratePrimitives
- found · rva `0x5BEA0` · va `0x7FFB63F0BEA0` · resolve `NONE` · extra `0x0`
- aliases: CSceneAnimatableObject::GeneratePrimitives
- needle: `48 8B C4 4C 89 48 20 4C 89 40 18 48 89 50 10 48 89 48 08 55 53 48 8D 68 E8 48 81 EC 08 01 00 00`

### GeneratePrimitives_Animated
- found · rva `0x78170` · va `0x7FFB63F28170` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 89 58 08 48 89 50 10 55 56 57 41 54 41 55 41 56 41 57 48 81 EC ? ? ? ? 44 0F 29 40 ? 33 F6`

### GeneratePrimitives_Static
- found · rva `0x7D7C0` · va `0x7FFB63F2D7C0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 89 58 20 4C 89 40 18 48 89 50 10 48 89 48 08 55 56 57 41 54 41 55 41 56 41 57 48 8D A8 ? ? ? ? 48 81 EC ? ? ? ? 44 0F 29 40`

### light_data_queue
- found · rva `0x921BE8` · va `0x7FFB647D1BE8` · resolve `RIPREL_3` · extra `0x8`
- aliases: SS_LightDataQueue
- needle: `48 8B 05 ?? ?? ?? ?? 48 C1 E1 04`

### light_scene_object
- found · rva `0x19F300` · va `0x7FFB6404F300` · resolve `REL32_1` · extra `0x0`
- aliases: SS_LightSceneObject
- needle: `E8 ?? ?? ?? ?? 44 0F 28 5C 24 60`

### pSceneSystem
- found · rva `0x5EB2B0` · va `0x7FFB6449B2B0` · resolve `NONE` · extra `0x0`
- aliases: SceneSystem_ptr
- needle: `53 63 65 6E 65 53 79 73 74 65 6D 5F 30 30 32 00`

### SceneSystem_Thread_RenderSceneDrawList
- found · rva `0xF35E0` · va `0x7FFB63FA35E0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 4C 89 44 24 18 48 89 4C 24 08 55 56 57 41 54 41 55 41 56 41 57 48 8D 6C 24 E0 48 81 EC 20 01 00 00`
- evidence: SCENESYSTEM.DLL

### SetupMapTone
- found · rva `0x18D2A0` · va `0x7FFB6403D2A0` · resolve `NONE` · extra `0x0`
- needle: `48 8B 05 ? ? ? ? 0F 57 C0 F3 0F 10 1D ? ? ? ? 83 78 58 00 74 ? C7 81 88 00 00 00 00 00 00 00 C7 81 8C 00 00 00 00 00 C8 42`

### SkyboxDrawArray
- found · rva `0x154FB0` · va `0x7FFB64004FB0` · resolve `NONE` · extra `0x0`
- needle: `45 85 C9 0F 8E ? ? ? ? 4C 8B DC`

### sort_primitives
- found · rva `0xED4C0` · va `0x7FFB63F9D4C0` · resolve `NONE` · extra `0x0`
- aliases: SortPrimitives, SS_SortPrimitives
- needle: `45 85 C9 0F 84 ?? ?? ?? ?? 55 56 57 48 83 EC 30`

### ToneMapUpdate
- found · rva `0x183C30` · va `0x7FFB64033C30` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC 20 48 8B FA 48 8D 0D ?? ?? ?? ?? B2 01 FF 15 ?? ?? ?? ?? 84 C0 74 72 48 8B 05 ?? ?? ?? ?? BA`

### UpdateLightObject
- found · rva `0x19F300` · va `0x7FFB6404F300` · resolve `NONE` · extra `0x0`
- needle: `48 89 54 24 ? 55 57 41 56 48 83 EC`

## schemasystem.dll (4)

### CSchemaSystem_InstallSchemaBindings
- found · rva `0x38DE0` · va `0x7FFB71B68DE0` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC 20 48 8B DA 48 8B D1 48 8D 0D ? ? ? ? E8 ? ? ? ? 85 C0 74 08 32 C0`
- evidence: SkyboxDrawArray removed: alias of DrawSkyboxArray (same address, identical needle).
- evidence: ============================================================================
- evidence: schemasystem.dll
- evidence: ============================================================================

### CSchemaSystem_RegisterModuleAndBuiltins
- found · rva `0x107D0` · va `0x7FFB71B407D0` · resolve `NONE` · extra `0x0`
- needle: `48 89 54 24 10 53 56 57 41 55 41 56 41 57 48 83 EC 48 45 33 ED 49 63 C0 33 FF 44 89 AC 24 90 00`

### CSchemaSystem_VerifySchemaBindingConsistency
- found · rva `0x58F0` · va `0x7FFB71B358F0` · resolve `NONE` · extra `0x0`
- needle: `88 54 24 10 55 53 57 41 54 41 55 48 8B EC 48 81 EC 80 00 00 00 65 48 8B 04 25 58 00 00 00`

### pSchemaSystem
- found · rva `0x76710` · va `0x7FFB71BA6710` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8D 05 ? ? ? ? C3 CC CC CC CC CC CC CC CC 48 89 5C 24 08 48 89 74`

## server.dll (67)

### BotNavIgnore
- found · rva `0x2B6C0A` · va `0x7FFB400B6C0A` · resolve `NONE` · extra `0x0`
- needle: `0F 84 ? ? ? ? 80 B8 ? ? ? ? 00 0F 84 ? ? ? ? 80 3D ? ? ? ? 00 74 15`
- evidence: CS_Script_SetModel removed: function fully stripped in build 14181, string "ScriptSetModel" has
- evidence: zero code xrefs (VScript registration table). Cannot discover without PDB/Hex-Rays.

### CAttributeList_SetOrAddAttributeValueByName
- found · rva `0x106ECA0` · va `0x7FFB40E6ECA0` · resolve `NONE` · extra `0x0`
- needle: `48 89 4C 24 08 53 41 55 41 56`
- evidence: ============================================================================
- evidence: server.dll
- evidence: ============================================================================

### CBaseEntity_DispatchSpawn
- found · rva `0xCA56D0` · va `0x7FFB40AA56D0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 48 8B DA 48 8B F9 48 85 C9 0F 84 ? ? ? ? 48 85 D2`

### CBaseEntity_EmitSoundFilter
- found · rva `0xF649A0` · va `0x7FFB40D649A0` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 4C 89 4C 24 ? 48 8B D9 45 8B C8`

### CBaseEntity_EmitSoundParams
- found · rva `0xD072A0` · va `0x7FFB40B072A0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 55 48 8B EC 48 81 EC ? ? ? ? 33 C0`

### CBaseEntity_SetGravityScale
- found · rva `0x3E4220` · va `0x7FFB401E4220` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC 30 F3 0F 10 81 FC 03 00 00 48 8B F9 0F 29 74 24 20 0F 28 F1 0F 2E C6 7A 02 74 27`

### CBaseEntity_SetMoveType
- found · rva `0x3E4CC0` · va `0x7FFB401E4CC0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 41 56 48 83 EC ? 41 0F B6 F0`

### CBaseFilter_InputTestActivator
- found · rva `0xB7F700` · va `0x7FFB4097F700` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 57 48 83 EC 20 48 8B 44 24 50 49 8B D9 48 8B 40 08 8B 00 83 F8 FF 0F 84 ? ? ? ? 4C 8B 15 ? ? ? ? 33 FF 4D 85 D2 0F 84 ? ? ? ? 83 F8 FE 0F 84 ? ? ? ? 8B C8 81 E1 ? ? ? ? 44 8B C1 48 C1 E9 09 4D 8B 0C CA 4D 85 C9 0F 84 ? ? ? ? 41 8B C8 81 E1 ? ? ? ? 48 6B D1 70 49 03 D1 0F 84 ? ? ? ? 39 42 10 75 ? 4C 8B 0D ? ? ? ? 41 8B C8 C1 F9 09 83 F9 3F 77 ? 48 63 C9 4D 8B 1C CA 4D 85 DB 74 ? 41 8B C8 81 E1 ? ? ? ? 48 6B D1 70 49 03 D3 74 ? 39 42 10 75 ? 48 8B 0A EB ? 48 8B CF 48 8B 49 10 48 8B 51 08 49 3B D1 74 ? 48 39 7A 60 74 ? 48 8B 4A 60 48 8B 51 18 49 3B D1 74 ? 48 39 7A 60 75 ? B8 ? ? ? ? 48 8B 5C 24 38 48 83 C4 20 5F C3 44 8B C0 41 81 E0 ? ? ? ? 4D 85 D2 74 ? 83 F8 FE 74 ? 41 8B C8 C1 F9 09 83 F9 3F 77 ? 48 63 C9 4D 8B 0C CA 4D 85 C9 74 ? 41 8B C8 81 E1 ? ? ? ? 48 6B D1 70 49 03 D1 74 ? 39 42 10 48 0F 45 D7 EB ? 48 8B D7 48 85 D2 74 ? 48 8B 3A 48 85 FF 74 ? 48 8B 5B 10 48 8D 0D ? ? ? ? 48 89 74 24 30 E8 ? ? ? ? 48 8B 03 48 8B CB FF 10 48 8B 13`

### CBaseModelEntity_SetModel
- found · rva `0xB6EDE0` · va `0x7FFB4096EDE0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180B31010(__int64 a1, __int64 a2)`
- needle: `40 53 48 83 EC 20 48 8B D9 4C 8B C2 48 8B 0D ? ? ? ? 48 8D 54 24 40 48 8B 01 FF 50 60 48 8B 54 24 40 48 8B CB E8 A5 20 00 00`

### CBasePlayerController_SetPawn
- found · rva `0xB71570` · va `0x7FFB40971570` · resolve `NONE` · extra `0x0`
- needle: `44 88 4C 24 ? 53 57 41 54 41 56 41 57 48 83 EC`

### CBasePlayerPawn_GetEyeAngles
- found · rva `0xB4A910` · va `0x7FFB4094A910` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 81 EC ? ? ? ? 48 8B F9 48 8B DA 48 8B 89 ? ? ? ? 48 85 C9`

### CBasePlayerPawn_GetEyePosition
- found · rva `0xB4AA80` · va `0x7FFB4094AA80` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 48 8B F9 48 8B DA 48 8B 89 ? ? ? ? 48 85 C9 74 ? 48 8B 01`

### CBasePlayerPawn_PhysicsSimulate
- found · rva `0xB62630` · va `0x7FFB40962630` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 18 48 89 74 24 20 55 57 41 54 41 56 41 57 48 8D 6C 24 F0`

### CBasePlayerPawn_PrePhysicsSimulate
- found · rva `0xB62FA0` · va `0x7FFB40962FA0` · resolve `NONE` · extra `0x0`
- needle: `4C 8B DC 49 89 5B 08 49 89 6B 10 49 89 73 18 57 48 83 EC 60 49 C7 43 C0 69 01 00 00`

### CBasePlayerPawn_RemovePlayerItem
- found · rva `0xAFFAB0` · va `0x7FFB408FFAB0` · resolve `NONE` · extra `0x0`
- needle: `48 85 D2 0F 84 ? ? ? ? 48 89 5C 24 ? 57 48 83 EC ? 48 8B DA 48 8B F9 E8`

### CBaseTrigger_EndTouch
- found · rva `0x14AB4E0` · va `0x7FFB412AB4E0` · resolve `NONE` · extra `0x0`
- needle: `40 53 41 55 48 83 EC ? 83 BA`

### CBaseTrigger_StartTouch
- found · rva `0x3E67C0` · va `0x7FFB401E67C0` · resolve `NONE` · extra `0x0`
- needle: `40 57 41 56 48 83 EC ? 48 8B 01`

### CCSGameRules_TerminateRound
- found · rva `0x960FF0` · va `0x7FFB40760FF0` · resolve `NONE` · extra `0x0`
- prototype: `_BYTE *__fastcall sub_1808FDAB0(__int64 a1, __int64 a2, unsigned int a3, __int64 a4)`
- needle: `48 8B C4 4C 89 48 20 48 89 48 08 55 41 54 41 56 41 57`

### CCSGameRules_Think
- found · rva `0x94AEB0` · va `0x7FFB4074AEB0` · resolve `NONE` · extra `0x0`
- prototype: `double __fastcall sub_1808D80F0(__int64 a1)`
- needle: `40 55 53 41 55 41 57 48 8D 6C 24 C1 48 81 EC A8 00 00 00 80 79 48 00 4C 8B F9 4C 8B 2D`

### CCSNavArea_IsValidNavMesh
- found · rva `0xDD6F70` · va `0x7FFB40BD6F70` · resolve `NONE` · extra `0x0`
- needle: `48 83 3D ? ? ? ? ? 0F 95 C0 C3 CC CC CC CC C2`

### CCSPlayer_ItemServices_CanAcquire
- found · rva `0x2419E0` · va `0x7FFB400419E0` · resolve `NONE` · extra `0x0`
- needle: `40 55 53 48 8D 6C 24 88 48 81 EC 78 01 00 00 8B 15`

### CCSPlayer_ItemServices_GiveNamedItem
- found · rva `0xAB3910` · va `0x7FFB408B3910` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 44 89 44 24`

### CCSPlayer_WeaponServices_CanUse
- found · rva `0xAFD730` · va `0x7FFB408FD730` · resolve `NONE` · extra `0x0`
- prototype: `bool __fastcall sub_180A9D0E0(__int64 thisptr, int weaponHandle)`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 56 57 41 54 41 56 41 57 48 83 EC ? 48 8B 01 48 8B FA 48 8B D9`

### CCSPlayer_WeaponServices_EquipWeapon
- found · rva `0xB01370` · va `0x7FFB40901370` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 48 83 79 ? ? 48 8B FA 48 8B D9 75 ? E8 ? ? ? ? 48 8B 53`

### CCSPlayerController_SwitchTeam
- found · rva `0xA97AE0` · va `0x7FFB40897AE0` · resolve `NONE` · extra `0x0`
- needle: `40 53 57 48 81 EC ? ? ? ? 48 8B D9 8B FA`

### CCSPlayerPawn_GiveNamedItem
- found · rva `0xAB3910` · va `0x7FFB408B3910` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180A54530(__int64 a1, const char *a2, int a3, __int64 a4, char a5, unsigned __int64 *a6)`
- needle: `48 89 5C 24 08 48 89 74 24 10 48 89 7C 24 20 44 89 44 24 18 55 41 54 41 55 41 56 41 57 48 8D 6C 24 ? 48 81 EC`

### CCSPlayerPawnBase_PostThink
- found · rva `0xD02800` · va `0x7FFB40B02800` · resolve `NONE` · extra `0x0`
- needle: `40 56 48 81 EC A0 00 00 00 65 48 8B 04 25 58 00 00 00`

### CCSPlayerPawnBase_SwitchTeam
- found · rva `0xA97AE0` · va `0x7FFB40897AE0` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180A37C70(__int64 a1, unsigned int a2)`
- needle: `40 53 57 48 81 EC 88 00 00 00 48 8B D9 8B FA 8B CA`

### CEntityIdentity_AcceptInput
- found · rva `0x13ACE40` · va `0x7FFB411ACE40` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 20 57 48 83 EC 40 48 8B DA 48 89 6C 24 50 48 8B D1`

### CEntityIdentity_SetEntityName
- found · rva `0x13AD240` · va `0x7FFB411AD240` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 57 48 83 EC 20 48 8B D9 4C 8B C2`

### CEntityInstance_AcceptInput
- found · rva `0x13AD0B0` · va `0x7FFB411AD0B0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 48 89 6C 24 18 48 89 74 24 20 57 48 81 EC 70 01 00 00 48 8B 02 48 8B E9 48 8B CA`

### CEntityIOOutput_FireOutputInternal
- found · rva `0x1391DF0` · va `0x7FFB41191DF0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 48 89 58 18 48 89 70 20 48 89 48 08`

### CEntitySystem_AddEntityIOEvent
- found · rva `0x591520` · va `0x7FFB40391520` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 55 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 20 FD FF FF`

### CGameEntitySystem_FindEntityByClassName
- found · rva `0xBF7490` · va `0x7FFB409F7490` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 68 45 33 C9`

### CGameEntitySystem_FindEntityByName
- found · rva `0xBF79C0` · va `0x7FFB409F79C0` · resolve `NONE` · extra `0x0`
- needle: `48 81 EC 88 ? ? ? 4D 85 C0`

### CGameEventManager_Init
- found · rva `0xBFFE40` · va `0x7FFB409FFE40` · resolve `NONE` · extra `0x0`
- needle: `40 53 48 83 EC ? 48 8B 01 48 8B D9 FF 50 ? 48 8B 03`

### CGamePlayerEquip_InputTriggerForActivatedPlayer
- found · rva `0xE40670` · va `0x7FFB40C40670` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 10 56 48 83 EC 20 48 8B 1A`

### CGamePlayerEquip_InputTriggerForAllPlayers
- found · rva `0xE31180` · va `0x7FFB40C31180` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_180D45B00(__int64 a1)`
- needle: `48 89 5C 24 08 48 89 74 24 10 55 57 41 54 41 56 41 57 48 8B EC 48 83 EC ? 4C 8B F1 48 8D 4D 40 E8 ? ? ? ?`

### CheckTransmit
- found · rva `0xDD11F0` · va `0x7FFB40BD11F0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 4C 89 48 20 48 89 50 10 48 89 48 08 55 48 8D A8 58 F7 FF FF`

### ClientPrint
- found · rva `0x984120` · va `0x7FFB40784120` · resolve `NONE` · extra `0x0`
- needle: `48 85 C9 0F 84 ? ? ? ? 48 89 5C 24 ? 55`

### CNavMesh_GetNearestNavArea
- found · rva `0x14BA9A0` · va `0x7FFB412BA9A0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 44 89 4C 24 ? 48 89 54 24 ? 48 89 4C 24 ? 55 56 57 41 54 41 55 41 56 41 57 48 8D AC 24`

### CreateEntityByName
- found · rva `0xBEA6B0` · va `0x7FFB409EA6B0` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 48 C6 44 24 30 00`

### CTakeDamageInfo
- found · rva `0x10AD750` · va `0x7FFB40EAD750` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 41 56 48 83 EC ? 45 33 F6 48 C7 41 10`

### CTriggerGravity_GravityTouch
- found · rva `0xFC83B0` · va `0x7FFB40DC83B0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 48 8B 02 48 8B F9 48 8B CA 48 8B DA FF 90 ? ? ? ? 84 C0 74 ? F3 0F 10 8F`

### DispatchParticleEffect
- found · rva `0xC4A450` · va `0x7FFB40A4A450` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 48 89 74 24 10 48 89 7C 24 18 4C 89 74 24 20 55 48 8D 6C 24 D1`

### FindUseEntity
- found · rva `0xABE840` · va `0x7FFB408BE840` · resolve `NONE` · extra `0x0`
- needle: `4C 89 44 24 ? F3 0F 11 4C 24 ? 55 53 56`

### GameSystem_Think_CheckSteamBan
- found · rva `0x1CB6E0` · va `0x7FFB3FFCB6E0` · resolve `NONE` · extra `0x0`
- needle: `48 89 54 24 10 55 53 57 41 54 41 55 48 8D 6C 24 C9 48 81 EC ? ? ? ? 48 8B 02 48 8B F9 48 8B CA 4C 8B EA FF 50 08 48 8B C8`

### GetCSWeaponDataFromKey
- found · rva `0x542C00` · va `0x7FFB40342C00` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 33 FF 4C 8B CA 8B D9`

### GetSpawnGroups
- found · rva `0x58AA70` · va `0x7FFB4038AA70` · resolve `NONE` · extra `0x0`
- needle: `40 56 48 83 EC ? 48 89 5C 24 ? 48 8D B1`

### GiveNamedItem
- found · rva `0xAB3910` · va `0x7FFB408B3910` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 44 89 44 24`

### Host_Say
- found · rva `0xCF5C70` · va `0x7FFB40AF5C70` · resolve `NONE` · extra `0x0`
- needle: `44 89 4C 24 ? 44 88 44 24`

### IGameSystem_InitAllSystems_pFirst
- found · rva `0x53EA33` · va `0x7FFB4033EA33` · resolve `NONE` · extra `0x0`
- needle: `48 8B 1D ? ? ? ? 48 85 DB 0F 84 ? ? ? ? BD`

### IGameSystem_LoopDestroyAllSystems_s_GameSystems
- found · rva `0x5436A6` · va `0x7FFB403436A6` · resolve `NONE` · extra `0x0`
- needle: `8B 05 ? ? ? ? 83 E8 ? 48 63 F8 0F 88`

### IGameSystem_LoopPostInitAllSystems_pEventDispatcher
- found · rva `0x543DC9` · va `0x7FFB40343DC9` · resolve `NONE` · extra `0x0`
- needle: `48 39 1D ? ? ? ? 74 ? 39 05`

### LegacyGameEventListener
- found · rva `0xC0DFB0` · va `0x7FFB40A0DFB0` · resolve `NONE` · extra `0x0`
- prototype: `void __fastcall sub_180B9BE80(__int64 a1, __int64 a2)`
- needle: `40 56 48 83 EC 60 48 63 42 58 48 8B F2 85 C0 74 0F 0F 88 ? ? ? ? 83 F8 40 0F 8D`

### NetworkStateChanged
- found · rva `0x13ABD50` · va `0x7FFB411ABD50` · resolve `NONE` · extra `0x0`
- needle: `4C 8B C2 48 8B D1 48 8B 09`

### ProcessUsercmds
- found · rva `0xB635C0` · va `0x7FFB409635C0` · resolve `NONE` · extra `0x0`
- needle: `48 8B C4 44 88 48 20 44 89 40 18 48 89 50 10 53`

### ServerMovementUnlock
- found · rva `0xAE5DE5` · va `0x7FFB408E5DE5` · resolve `NONE` · extra `0x0`
- needle: `0F 86 AF ? ? ? 0F 57 C0 0F 2E C2`
- evidence: --- CS2Fixes additions (verified, windows bytes) ---

### SetGroundEntity
- found · rva `0xE90C30` · va `0x7FFB40C90C30` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 55 56 57 41 55 41 57 48 83 EC ? 44 8B 89`

### TraceBullet
- found · rva `0x262190` · va `0x7FFB40062190` · resolve `NONE` · extra `0x0`
- needle: `50 48 8B CF 48 89 5C 24 20 E8 ? ? ? ? F3 41 0F 10 56 FC 48 8D 4D D0 48 8B 7D 80 48 8B D6 0F 5A D2 E8 ? ? ? ? 41 B9 01 00 00 00`

### TraceFunc
- found · rva `0xBD7780` · va `0x7FFB409D7780` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 41 54 41 56 41 57 48 81 EC ? ? ? ? 45 33 E4`

### TriggerPush_Touch
- found · rva `0x8C0560` · va `0x7FFB406C0560` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1808C0A20(__int64 a1, __int64 a2)`
- needle: `48 89 5C 24 08 48 89 7C 24 10 55 48 8D 6C 24 ? 48 81 EC ? ? ? ? 48 8B 02 48 8B F9 48 8B CA 48 8B DA`

### UTIL_ClientPrintAll
- found · rva `0xFE4F10` · va `0x7FFB40DE4F10` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? 8B E9 49 8B D9`

### UTIL_CreateEntityByName
- found · rva `0xBEA6B0` · va `0x7FFB409EA6B0` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC ? C6 44 24 ? ? 4C 8B C1`

### UTIL_Remove
- found · rva `0xC2BC90` · va `0x7FFB40A2BC90` · resolve `NONE` · extra `0x0`
- needle: `48 85 C9 74 ? 48 8B D1 48 8B 0D ? ? ? ?`

### UTIL_SayText2Filter
- found · rva `0xDBD20` · va `0x7FFB3FEDBD20` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 48 48 8D 05 05 8C 07 00 48 89 44 24 28 4C 8D 4C 24 20`

### UTIL_SayTextFilter
- found · rva `0xDBDE0` · va `0x7FFB3FEDBDE0` · resolve `NONE` · extra `0x0`
- needle: `48 83 EC 48 48 8D 05 45 8B 07 00 48 89 44 24 28 4C 8D 4C 24 20`

## soundsystem.dll (7)

### CSosOperatorSystem_StartSoundEvent
- found · rva `0x1C5B70` · va `0x7FFB68245B70` · resolve `NONE` · extra `0x0`
- needle: `40 53 55 56 48 83 EC 20 83 B9 ?? ?? ?? ?? 00 49 8B D8 48 8B F2 48 8B E9 74 ?? C7 02 00 00 00 00`
- evidence: ============================================================================
- evidence: soundsystem.dll
- evidence: ============================================================================

### play_sound
- found · rva `0x1ECAF0` · va `0x7FFB6826CAF0` · resolve `NONE` · extra `0x0`
- needle: `4C 8B DC 55 41 55 41 56 41 57`

### PlayVSnd
- found · rva `0x1EC870` · va `0x7FFB6826C870` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 55 48 8D 6C 24 ? 48 81 EC ? ? ? ? 33 F6 C7 45 ? ? ? ? ? 4C 8B C1`
- evidence: --- cspatterns.dev additions (verified 07/06/2026) -----------------------

### PlayVSound
- found · rva `0x3438E0` · va `0x7FFB683C38E0` · resolve `NONE` · extra `0x0`
- prototype: `_UNKNOWN **__fastcall sub_180349840(__int64 a1, __int64 a2, int a3, int a4)`
- needle: `48 8B C4 48 89 58 08 57 48 81 EC ? ? ? ? 33 FF 48 8B D9`

### pSoundChannels
- found · rva `0xFFFFFFFF837B97EB` · va `0x7FFAEB8397EB` · resolve `RIPREL` · extra `0x0`
- needle: `40 53 55 56 48 83 EC ? 80 B9 C0 04 00 00 ? 49 8B E8 8B F2 48 8B D9 75 17 C6 81 C0 04 00 00 ? 48 8B 05 ? ? ? ? 8B 49 30`

### pSoundSystem
- found · rva `0x535340` · va `0x7FFB685B5340` · resolve `RIPREL_3` · extra `0x0`
- prototype: `__int64 (__fastcall ***sub_18005D880())()`
- needle: `48 8D 05 ? ? ? ? C3 CC CC CC CC CC CC CC CC 48 83 EC 28 48 89 15 ? ? ? ? 4C 89 05 ? ? ? ?`

### SomeUtlSymbolFunc
- found · rva `0xACA40` · va `0x7FFB6812CA40` · resolve `NONE` · extra `0x0`
- prototype: `__int64 __fastcall sub_1800B0740(__int64 a1, unsigned int a2)`
- needle: `48 89 74 24 18 57 48 83 EC 20 48 63 F2 48 8B F9 3B 71 30`

## tier0.dll (19)

### cvar_find_first
- found · rva `0x6C8C0` · va `0x7FFB723AC8C0` · resolve `NONE` · extra `0x0`
- aliases: CvarGetFirstIndex, fnGetFirstConvarIndex
- needle: `48 89 74 24 ? 48 89 7C 24 ? 41 56 48 83 EC ? 48 8B F2 48 8D B9`

### cvar_find_next
- found · rva `0x6CA00` · va `0x7FFB723ACA00` · resolve `NONE` · extra `0x0`
- aliases: fnGetNextConvarIndex
- needle: `40 53 55 56 41 56 41 57 48 83 EC 30 49 8B D8`

### CvarGetByIndex
- found · rva `0x6C5F0` · va `0x7FFB723AC5F0` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B DA 48 8D B9 ? ? ? ? 48 8B F1 FF 15 ? ? ? ? 8B D0 39 47 ? 75 ? 66 FF 47 ? EB ? 8B 07 90 85 C0 75 ? B9 ? ? ? ? F0 0F B1 0F 75 ? 66 C7 47 ? ? ? 89 57 ? EB ? 48 8B CF E8 ? ? ? ? BA`

### CvarGetNextIndex
- found · rva `0x6CA00` · va `0x7FFB723ACA00` · resolve `NONE` · extra `0x0`
- needle: `40 53 55 56 41 56 41 57 48 83 EC ? 49 8B D8 48 8D B1 ? ? ? ? 4C 8B F2 48 8B E9 FF 15 ? ? ? ? 8B D0 39 46 ? 75 ? 66 FF 46 ? EB ? 8B 06 90 85 C0 75 ? B9 ? ? ? ? F0 0F B1 0E 75 ? 66 C7 46 ? ? ? 89 56 ? EB ? 48 8B CE E8 ? ? ? ? 41 BF ? ? ? ? 48 89 7C 24 ? 4C 89 6C 24 ? 66 41 3B DF 74 ? 41 BD ? ? ? ? 66 44 85 6D`

### GetICVarFactory
- found · rva `0x685B0` · va `0x7FFB723A85B0` · resolve `NONE` · extra `0x0`
- needle: `E9 8B 63 1A 00 CC CC CC CC CC CC CC CC CC CC CC`

### kv3_alloc
- found · rva `0x214E30` · va `0x7FFB72554E30` · resolve `NONE` · extra `0x0`
- aliases: KV3Alloc
- needle: `40 53 48 83 EC 30 80 FA 06 0F B6 C2 41 B9 16`

### kv3_destroy
- found · rva `0x21B620` · va `0x7FFB7255B620` · resolve `NONE` · extra `0x0`
- aliases: KV3Destroy
- needle: `40 57 41 57 48 83 EC 38 4C 8B 01 44 8B FA 49 8B C0 48 8B F9 48 C1 E8 02`

### kv3_load
- found · rva `0xFFFFFFFF895A6DA4` · va `0x7FFAFB8E6DA4` · resolve `REL32_1` · extra `0x0`
- needle: `44 24 28 48 89 7C 24 20 E8 ?? ?? ?? ?? 0F B6 D8 8B 4C 24 44`

### Kv3Destroy
- found · rva `0x21B620` · va `0x7FFB7255B620` · resolve `NONE` · extra `0x0`
- aliases: kv3_destroy
- needle: `40 57 41 57 48 83 EC 38 4C 8B 01 44 8B FA 49 8B C0 48 8B F9 48 C1 E8 02`

### Kv3SetType
- found · rva `0x214E30` · va `0x7FFB72554E30` · resolve `NONE` · extra `0x0`
- aliases: kv3_alloc
- needle: `40 53 48 83 EC 30 80 FA 06 0F B6 C2 41 B9 16`

### LoadKeyValues
- found · rva `0x1248E0` · va `0x7FFB724648E0` · resolve `REL32_1` · extra `0x0`
- aliases: oLoadKeyValues
- needle: `E8 ? ? ? ? 8B 4C 24 34 0F B6 D8`
- evidence: ============================================================================
- evidence: tier0.dll
- evidence: ============================================================================

### LoadKV3
- found · rva `0x124810` · va `0x7FFB72464810` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 08 57 48 83 EC 70 4C 8B D1 48 C7 C0 FF FF FF FF 48 FF C0 41 80 3C 00 00 75 F6`

### log_internal
- found · rva `0x127CD0` · va `0x7FFB72467CD0` · resolve `REL32_1` · extra `0x0`
- needle: `E8 ?? ?? ?? ?? 44 8B 55 B3`

### pCVar
- found · rva `0x3AC670` · va `0x7FFB726EC670` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8D 05 ? ? ? ? C3 CC CC CC CC CC CC CC CC E9`

### pCvarRegistry
- found · rva `0x3A9568` · va `0x7FFB726E9568` · resolve `RIPREL_3` · extra `0x0`
- needle: `48 8B 0D ? ? ? ? 48 85 C9 74 ? 48 8B 01 FF 90 48 01 00 00`
- evidence: g_pCVar — the CCvar* the registry uses as `this` for GetConVarData/GetFirstConVar.
- evidence: Anchors the ConVars dumper's read-only walk of the convar/concommand storage.

### Plat_FloatTime
- found · rva `0x1420D0` · va `0x7FFB724820D0` · resolve `NONE` · extra `0x0`
- prototype: `double __fastcall Plat_FloatTime()`
- needle: `48 83 EC 28 48 83 3D ? ? ? ? 00 75 05 E8 ? ? ? ? 48 8D 4C 24 30 FF 15 ? ? ? ? 48 8B 4C 24 30 48 8B 05 ? ? ? ? 48 3B C8 73 05 48 8B C8 EB 07 48 89 0D ? ? ? ? 48 2B 0D ? ? ? ? 0F 57 C0 78 12`

### Plat_GetTime
- found · rva `0x141F10` · va `0x7FFB72481F10` · resolve `NONE` · extra `0x0`
- prototype: `unsigned __int64 __fastcall Plat_GetTime()`
- needle: `48 83 EC 28 48 8D 4C 24 30 E8 ? ? ? ? 48 8B 44 24 30 48 83 C4 28 C3`

### Plat_MSTime
- found · rva `0x142150` · va `0x7FFB72482150` · resolve `NONE` · extra `0x0`
- prototype: `unsigned __int64 __fastcall Plat_MSTime()`
- needle: `40 53 48 83 EC 20 48 8B 1D ? ? ? ? 48 85 DB 75 0C E8 ? ? ? ? 48 8B 1D ? ? ? ? 48 8D 4C 24 30 FF 15 ? ? ? ? 48 8B 44 24 30 48 8B 0D ? ? ? ? 48 3B C1 73 05 48 8B C1 EB 07 48 89 05 ? ? ? ? 48 2B 05 ? ? ? ? 33 D2 48 F7 F3 48 8B C8 48 69 C2 E8 03 00 00 69 C9 E8 03 00 00`

### UtlBuffer
- found · rva `0x53D60` · va `0x7FFB72393D60` · resolve `NONE` · extra `0x0`
- needle: `48 89 5C 24 ? 57 48 83 EC ? 8B 41 ? 8D 7A`
