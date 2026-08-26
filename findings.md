# Análise de Offsets - Diagnóstico Completo

## Issue 1: `dwSoundSystem` Padrão Desatualizado
- **Status**: ❌ OUTDATED
- **Arquivo**: `src/analysis/offsets.rs` (line 126)
- **Padrão Atual**: `488d05${'} c3 cccccccccccccccc 488915`
- **Action**: Precisa atualizar ou remover

## Issue 2: 15 Patterns Duplicados (~44 matches)
- **Patterns**: AcceptInput, CreateInterface, DrawSkyboxArray, ExecuteStringCommand, FrameUpdate, GeneratePrimitives, GiveNamedItem, Init, ProcessServerInfo, SetBodyGroup, SetBodygroup, SetMeshGroupMask (2x), SetModel, SwitchTeam, TerminateRound
- **Causa**: Patterns genéricos — precisam de mais bytes
- **Solução**: Usar `pattern_synth` de `patterns.json` (já tem bytes extras)

## Issue 3: Offsets Verificados ✓ CORRETOS
Comparados com `include/schemas/client_dll.hpp`:
- ✓ `m_iHealth = 0x34C` 
- ✓ `m_iTeamNum = 0x3E7`
- ✓ `m_pGameSceneNode = 0x330`
- ✓ `m_fFlags = 0x3F4` / `0x63` (2 classes, ambos corretos)
- ✓ `m_vecAbsVelocity = 0x3F8`
- ✓ `m_vecViewOffset = 0xE78`
- ✓ `m_pWeaponServices = 0x1208`
- ✓ `m_ArmorValue = 0x1CA4`
- ✓ `m_bIsScoped = 0x1C78`
- ✓ `m_iShotsFired = 0x1C8C`
- ✓ `m_bPawnIsAlive = 0x91C`
- ✓ `m_iCompetitiveRanking = 0x888`
- ✓ `m_hActiveWeapon = 0x60`
- ✓ `m_hMyWeapons = 0x48`
- ❌ `m_hPawn = 0x0` → SHOULD BE `0x6BC`
- ✓ `m_iCompetitiveRankType` (needs verification)

## Próximas Ações
1. Validar `m_hPawn` offset com IDA (aberto)
2. Tighten 15 patterns usando pattern_synth
3. Atualizar/remover dwSoundSystem
4. Commit com findings
