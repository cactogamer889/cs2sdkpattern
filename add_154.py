"""
Add ALL 154 patterns from user's code into database.rs.
"""
import re

# Read database
with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

# All 154 patterns from user's code
patterns = [
    # client.dll
    ("CreateMove", "client.dll", "48 8B C4 4C 89 40 ? 48 89 48 ? 55 53 57"),
    ("OverrideView", "client.dll", "40 53 57 48 83 EC ? 48 8B FA E8"),
    ("DrawScopeOverlay", "client.dll", "48 8B C4 53 57 48 83 EC ? 48 8B FA"),
    ("DrawLegs", "client.dll", "4C 8B DC 55 53 56 57 41 57"),
    ("ValidateInput", "client.dll", "40 53 48 83 EC ? 48 8B D9 E8 ? ? ? ? 33 C0 C6 83 ? ? ? ? 00 48 C7 83"),
    ("GetViewAngles", "client.dll", "4C 8B C1 85 D2 74 ? 48 8D 05"),
    ("SetViewAngles", "client.dll", "85 D2 75 ? 48 63 81"),
    ("DrawSmokeVertex", "client.dll", "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 41 56 41 57 48 83 EC ? 48 8B 9C 24 ? ? ? ? 4D 8B F8"),
    ("GetChatObject", "client.dll", "48 8B 05 ? ? ? ? C3 ? ? ? ? ? ? ? ? 48 8B 05 ? ? ? ? 48 8D 0D"),
    ("SendChatMessage", "client.dll", "4C 89 44 24 ? 4C 89 4C 24 ? 53 B8"),
    ("RegenerateWeaponSkins", "client.dll", "48 83 EC ? E8 ? ? ? ? 48 85 C0 0F 84 ? ? ? ? 48 8B 10"),
    ("LevelInit", "client.dll", "48 89 74 24 ? 57 48 83 EC ? 48 8B 0D ? ? ? ? 48 8B FA"),
    ("LevelShutdown", "client.dll", "48 83 EC ? 48 8B 0D ? ? ? ? 48 8D 15 ? ? ? ? 45 33 C9 45 33 C0 ? ? ? FF 50 ? 48 85 C0 74 ? 48 8B 0D ? ? ? ? 48 8B D0 ? ? ? 41 FF 50 ? 48 83 C4"),
    ("FlashOverlay", "client.dll", "85 D2 0F 88 ? ? ? ? 48 89 4C 24 ? 55 56"),
    ("TraceShape", "client.dll", "48 89 54 24 ? 48 89 4C 24 ? 55 53 56 57 41 54 41 56 41 57 48 8D AC 24 ? ? ? ? B8"),
    ("ChangeModel", "client.dll", "40 53 48 83 EC ? 48 8B D9 4C 8B C2 48 8B 0D ? ? ? ? 48 8D 54 24"),
    ("FrameStageNotify", "client.dll", "48 89 5C 24 ? 48 89 6C 24 ? 57 48 83 EC ? 48 8B F9 33 ED"),
    ("OnAddEntity", "client.dll", "48 89 74 24 ? 57 48 83 EC ? 41 B9 ? ? ? ? 41 8B C0 41 23 C1 48 8B F2 41 83 F8 ? 48 8B F9 44 0F 45 C8 41 81 F9 ? ? ? ? 73 ? FF 81"),
    ("OnRemoveEntity", "client.dll", "48 89 74 24 ? 57 48 83 EC ? 41 B9 ? ? ? ? 41 8B C0 41 23 C1 48 8B F2 41 83 F8 ? 48 8B F9 44 0F 45 C8 41 81 F9 ? ? ? ? 73 ? FF 89"),
    ("UpdateGlobalVars", "client.dll", "48 8B 0D ? ? ? ? 4C 8D 05 ? ? ? ? 48 85 D2"),
    ("ForceButtonsDown", "client.dll", "48 89 5C 24 ? 48 89 6C 24 ? 57 48 81 EC ? ? ? ? 48 83 79 ? 00"),
    ("DrawCrosshair", "client.dll", "48 89 5C 24 ? 57 48 83 EC ? 48 8B D9 E8 ? ? ? ? 48 85 C0"),
    ("UpdatePostProcessing", "client.dll", "48 85 D2 0F 84 ? ? ? ? 48 89 5C 24 ? 57 48 83 EC ? ? ? 00 48 8B DA 48 8B F9 0F 84 ? ? ? ? 48 8D 15"),
    ("UpdateSkybox", "client.dll", "48 89 5C 24 ? 57 48 83 EC ? 48 8B F9 E8 ? ? ? ? 48 8B 47"),
    ("CalcViewmodel", "client.dll", "40 55 53 56 41 56 41 57 48 8B EC"),
    ("EquipItemInLoadout", "client.dll", "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 89 54 24 ? 57 41 54 41 55 41 56 41 57 48 83 EC ? 0F B7 FA"),
    ("ComputeRandomSeed", "client.dll", "48 89 5C 24 ? 57 48 81 EC ? ? ? ? ? ? ? ? 48 8D 8C 24"),
    ("SetTypeKV3", "client.dll", "40 53 48 83 EC ? 80 FA"),
    ("DrawTeamIntro", "client.dll", "48 83 EC ? ? ? ? ? 44 38 89"),
    ("ShowMessageBox", "client.dll", "44 88 4C 24 ? 53 41 56"),
    ("SetPlayerReady", "client.dll", "40 53 48 83 EC ? 48 8B DA 48 8D 15 ? ? ? ? 48 8B CB FF 15"),
    ("CreateParticleEffect", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? F3 0F 10 1D ? ? ? ? 41 8B F8 8B DA 4C 8D 05"),
    ("UnknownParticleFunction", "client.dll", "40 56 48 83 EC ? 41 8B F0"),
    ("CacheParticleEffect", "client.dll", "4C 8B DC 53 48 81 EC ? ? ? ? F2 0F 10 05"),
    ("GetParticleManager", "client.dll", "48 8B 05 ? ? ? ? C3 ? ? ? ? ? ? ? ? 48 89 5C 24 ? 57 B8"),
    ("SetMeshGroupMask", "client.dll", "40 53 48 83 EC ? ? ? ? 48 8B D9 4C 39 81"),
    ("InitTraceData", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8D 79 ? 33 F6 C7 47"),
    ("InitTraceInfo", "client.dll", "40 55 41 55 41 57 48 83 EC"),
    ("InitFilter", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 0F B6 41 ? 33 FF 24"),
    ("CreateTrace", "client.dll", "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 41 56 41 57 48 83 EC ? ? ? ? ? 4D 8D 71"),
    ("GetTraceInfo", "client.dll", "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 81 EC ? ? ? ? 48 8B E9 0F 29 74 24"),
    ("HandleBulletPenetration", "client.dll", "48 8B C4 44 89 48 ? 48 89 50 ? 48 89 48 ? 55 57"),
    ("GetEntityByIndex", "client.dll", "4C 8D 49 ? 81 FA"),
    ("GetLocalPawn", "client.dll", "48 83 EC ? 83 F9 ? 75 ? 48 8B 0D ? ? ? ? 48 8D 54 24 ? ? ? ? FF 90 ? ? ? ? ? ? 48 63 C1 4C 8D 05"),
    ("GetLocalController", "client.dll", "48 83 EC ? 83 F9 ? 75 ? 48 8B 0D ? ? ? ? 48 8D 54 24 ? ? ? ? FF 90 ? ? ? ? ? ? 48 63 C1 48 8D 0D ? ? ? ? ? ? ? ? 48 83 C4 ? C3"),
    ("ReportHit", "client.dll", "40 53 48 83 EC ? 48 8D 05 ? ? ? ? 48 8D 59"),
    ("RenderDecals", "client.dll", "44 88 4C 24 ? 55 53 41 54"),
    ("SetupMapInfo", "client.dll", "48 8B C4 48 89 58 ? 48 89 68 ? 48 89 70 ? 57 48 81 EC ? ? ? ? 0F 29 70 ? 48 8B EA 0F 29 78 ? 45 33 C0"),
    ("GetInaccuracy", "client.dll", "48 89 5C 24 ? 55 56 57 48 81 EC ? ? ? ? 44 0F 29 84 24"),
    ("MatchFoundHandler", "client.dll", "48 83 EC ? 48 8B 0D ? ? ? ? 48 85 C9 74 ? ? ? ? 48 89 7C 24"),
    ("PanoramaEvent", "client.dll", "40 56 57 41 57 48 83 EC ? 48 8B 3D ? ? ? ? 4D 85 C0"),
    ("FindHudElement", "client.dll", "40 53 48 83 EC ? 48 8B 05 ? ? ? ? 48 8B D9 48 85 C0 74 ? 48 89 5C 24"),
    ("EmitPanoramaSound", "client.dll", "40 53 48 81 EC ? ? ? ? ? ? ? 48 8B 05"),
    ("IsDemoOrHLTV", "client.dll", "48 83 EC ? 48 8B 0D ? ? ? ? ? ? ? FF 90 ? ? ? ? 84 C0 75 ? 38 05"),
    ("GetMapBspName", "client.dll", "48 8B 0D ? ? ? ? ? ? ? 48 FF A0 ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? 48 89 5C 24 ? 57 48 83 EC ? 41 8B D8"),
    ("GetPlayerModel", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D ? ? ? ? 33 C9"),
    ("GetGameModeName", "client.dll", "48 83 EC ? 48 8B 0D ? ? ? ? ? ? ? FF 90 ? ? ? ? 48 85 C0 74 ? 48 8B 0D ? ? ? ? ? ? ? 4C 8B 42"),
    ("GetMapName", "client.dll", "48 83 EC ? 48 8B 0D ? ? ? ? ? ? ? FF 90 ? ? ? ? 48 8B C8 48 83 C4"),
    ("GetServerName", "client.dll", "40 53 48 83 EC ? 48 8B D9 48 8B 0D ? ? ? ? 48 85 C9 74 ? E8 ? ? ? ? 48 85 C0"),
    ("IsLocalPlayerWatchingOwnDemo", "client.dll", "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B 0D"),
    ("IsOverwatch", "client.dll", "48 83 EC ? E8 ? ? ? ? 0F B6 40 ? 48 83 C4 ? C3"),
    ("SubmitCommendation", "client.dll", "48 89 74 24 ? 55 57 41 56 48 8D 6C 24 ? 48 81 EC ? ? ? ? 48 8B CA"),
    ("SubmitPlayerReport", "client.dll", "48 89 5C 24 ? 56 48 83 EC ? 48 8B CA"),
    ("ShouldShowHudElements", "client.dll", "48 83 EC ? 48 8B 0D ? ? ? ? 48 85 C9 74 ? E8 ? ? ? ? 84 C0 74"),
    ("GetPlayerTeamName", "client.dll", "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA 48 8B EA"),
    ("IsLatched", "client.dll", "0F B6 81 ? ? ? ? C3 ? ? ? ? ? ? ? ? 48 83 EC ? 33 C9"),
    ("DrawOverhead", "client.dll", "40 53 48 83 EC ? 48 8B D9 83 FA ? 75"),
    ("CalculateWorldSpaceBones", "client.dll", "48 89 4C 24 ? 55 53 56 57 41 54 41 55 41 56 41 57 B8 ? ? ? ? E8 ? ? ? ? 48 2B E0 48 8D 6C 24 ? 48 8B 81"),
    ("CreateNewSubtickMoveStep", "client.dll", "48 89 5C 24 ? 57 48 83 EC ? 33 DB 48 8B F9 48 85 C9 75 ? B9 ? ? ? ? E8 ? ? ? ? 48 85 C0 74 ? 45 33 C0 33 D2 48 8B C8 E8 ? ? ? ? 48 8B D8"),
    ("Shutdown", "client.dll", "48 8B C4 48 81 EC ? ? ? ? 8B 0D"),
    ("GetSoCache", "client.dll", "48 89 5C 24 ? 57 48 83 EC ? 4C 8B 52"),
    ("SetAttribute", "client.dll", "48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? 66 0F 6E CA 49 8B F0 66 0F 70 C9 00 8B EA 48 8B F9 45 33 C9"),
    ("HasOngoingMatch", "client.dll", "0F B6 05 ? ? ? ? 24 ? C3"),
    ("ActionReconnectToOngoingMatch", "client.dll", "48 83 EC ? F6 05 ? ? ? ? ? 74 ? 48 8B 0D"),
    ("ActionAbandonOngoingMatch", "client.dll", "40 57 48 83 EC ? 33 FF"),
    ("ActionMatchmaking", "client.dll", "48 89 5C 24 ? 55 57 41 56 48 81 EC ? ? ? ? 48 8B 0D"),
    ("GetCooldownSecondsRemaining", "client.dll", "48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? A8 ? 74 ? 48 8D 4C 24"),
    ("GetCooldownType", "client.dll", "8B 15 ? ? ? ? 8D 42 ? 83 F8"),
    ("CooldownIsPermanent", "client.dll", "8B 0D ? ? ? ? 8D 41 ? A9"),
    ("GetCooldownReason", "client.dll", "8B 05 ? ? ? ? 48 8D 15 ? ? ? ? FF C8"),
    ("ActionAcknowledgePenalty", "client.dll", "E9 ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? 48 89 5C 24 ? 48 89 74 24 ? 57 48 81 EC ? ? ? ? 41 8B D9"),
    ("ShowFairplayGuidelinesForCooldown", "client.dll", "8B 05 ? ? ? ? 32 D2"),
    ("GetTournamentTeamCount", "client.dll", "40 53 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D"),
    ("GetTournamentTeamNameByIndex", "client.dll", "40 53 48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? 49 63 D8 A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D"),
    ("GetTournamentTeamTagByIndex", "client.dll", "40 53 48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? 49 63 D8 A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D"),
    ("GetTournamentTeamFlagByIndex", "client.dll", "40 53 48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? 49 63 D8 A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D"),
    ("GetTournamentTeamNameById", "client.dll", "48 89 5C 24 ? 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? 41 8B F8 A8 ? 0F 84 ? ? ? ? 48 8B 05"),
    ("GetTournamentTeamTagById", "client.dll", "48 89 5C 24 ? 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? 41 8B F8 A8 ? 74"),
    ("GetTournamentTeamFlagById", "client.dll", "48 89 5C 24 ? 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? 41 8B F8 A8 ? 0F 84 ? ? ? ? 48 8B 05"),
    ("GetTournamentStageCount", "client.dll", "40 53 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? A8 ? 74 ? 48 8B 05"),
    ("GetTournamentStageNameByIndex", "client.dll", "40 53 48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? 49 63 D8 A8 ? 74 ? 48 8B 05"),
    ("GetDirectChallengeCode", "client.dll", "48 83 EC ? F7 05"),
    ("GetDirectChallengeCodeForClan", "client.dll", "48 81 EC ? ? ? ? 85 D2"),
    ("GenerateDirectChallengeCode", "client.dll", "48 83 EC ? E8 ? ? ? ? 48 8B 05"),
    ("ValidateDirectChallengeCode", "client.dll", "40 53 57 48 83 EC ? 49 8B F8 48 8B DA 48 85 D2"),
    ("GetRotatingOfficialMapGroupCurrentState", "client.dll", "48 81 EC ? ? ? ? 48 8B CA 48 8D 15"),
    ("GetCurrentDisplayMode", "client.dll", "40 55 56 48 8D 6C 24 ? 48 81 EC ? ? ? ? 48 8B 0D"),
    ("GetGraphicsDriverInfo", "client.dll", "48 89 5C 24 ? 55 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 ? ? ? ? 48 81 EC ? ? ? ? 4C 8B E2 48 8D 4D"),
    ("GetSettingInfo", "client.dll", "40 55 56 57 41 54 41 55 41 56 41 57 48 81 EC ? ? ? ? 48 8D 6C 24 ? 83 7A ? 00"),
    ("SetSettingString", "client.dll", "48 89 74 24 ? 57 48 81 EC ? ? ? ? 48 8D 4C 24 ? 49 8B F8"),
    ("GetSettingString", "client.dll", "40 53 48 83 EC ? 48 8D 4C 24 ? E8 ? ? ? ? 48 8B 54 24"),
    ("CreateSession", "client.dll", "40 55 48 8D AC 24 ? ? ? ? 48 81 EC ? ? ? ? 48 8B 0D ? ? ? ? ? ? ? FF 50"),
    ("StartMatchmaking", "client.dll", "48 89 5C 24 ? 48 89 6C 24 ? 56 57 41 56 48 83 EC ? 48 8B F9 49 8B D9"),
    ("CloseSession", "client.dll", "48 8B 0D ? ? ? ? ? ? ? 48 FF A0 ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? C2 00 00"),
    ("IsSessionActive", "client.dll", "48 83 EC ? 48 8B 0D ? ? ? ? ? ? ? FF 50 ? 48 85 C0 0F 95 C0 48 83 C4 ? C3"),
    ("UpdateSessionSettings", "client.dll", "48 89 5C 24 ? 57 48 83 EC ? 48 8B 0D ? ? ? ? 48 8B DA ? ? ? FF 50"),
    ("GetSessionSettings", "client.dll", "40 53 48 83 EC ? 48 8B 0D ? ? ? ? 48 8B DA ? ? ? FF 50 ? 48 85 C0"),
    ("LaunchTrainingMap", "client.dll", "E9 ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? 48 89 5C 24 ? 57 48 81 EC ? ? ? ? 48 8B 05"),
    ("LaunchWarmupMap", "client.dll", "48 89 5C 24 ? 57 48 81 EC ? ? ? ? 48 8B 05 ? ? ? ? 48 8D 3D"),
    ("GetMapWaitTimeInSeconds", "client.dll", "48 83 EC ? 49 8B C0 4C 8B D2 48 85 D2 74 ? 48 85 C0 74 ? 48 8D 4C 24 ? 41 B0 ? 48 89 4C 24 ? 4C 8D 4C 24 ? 49 8B CA 48 8B D0 E8 ? ? ? ? 84 C0 74"),
    ("GetPlayersInQueueForMap", "client.dll", "48 83 EC ? 49 8B C0 4C 8B D2 48 85 D2 74 ? 48 85 C0 74 ? 48 8D 4C 24 ? 41 B0 ? 48 89 4C 24 ? 4C 8D 4C 24 ? 49 8B CA 48 8B D0 E8 ? ? ? ? 84 C0 74"),
    ("IsPartyMember", "client.dll", "48 89 5C 24 ? 57 48 83 EC ? 48 85 D2 74"),
    ("KickPlayer", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B D9 48 8B F2 48 8B 0D"),
    ("StopMatchmaking", "client.dll", "48 8B 41 ? 48 8D 15 ? ? ? ? 48 83 C1"),
    ("GetTimeSpentMatchmaking", "client.dll", "40 53 48 83 EC ? 48 8B D9 FF 15 ? ? ? ? 2B 43"),
    ("GetMatchmakingStatusString", "client.dll", "40 53 48 83 EC ? 8B 15 ? ? ? ? 48 8B D9 65 48 8B 04 25 ? ? ? ? B9"),
    ("GetHostSteamId", "client.dll", "40 53 48 83 EC ? 48 8B 0D ? ? ? ? ? ? ? FF 50 ? 48 8B 0D"),
    ("GetConfirmedMatchPlayerCount", "client.dll", "48 8B 05 ? ? ? ? 48 8D 0D ? ? ? ? 48 85 C0 48 0F 45 C8 48 83 C1"),
    ("GetReachableDataCenters", "client.dll", "48 89 54 24 ? 53 55 56 57 41 54 41 57"),
    ("ChangeTeammateColor", "client.dll", "48 83 EC ? 8B 0D ? ? ? ? 65 48 8B 04 25 ? ? ? ? BA ? ? ? ? ? ? ? ? ? ? ? 39 05"),
    ("IsFakePlayer", "client.dll", "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8"),
    ("GetPlayerStatus", "client.dll", "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 41 54 41 55 41 56 41 57 48 83 EC ? 4C 8B E2"),
    ("GetPlayerPremierRankStatsObject", "client.dll", "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? ? ? ? 48 8B DA 48 8B 7F"),
    ("IsPlayerConnected", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D"),
    ("IsPlayerAlive", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D"),
    ("GetPlayerPing", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D"),
    ("GetPlayerKills", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D"),
    ("GetPlayerRoundKills", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D"),
    ("GetPlayerAssists", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D"),
    ("GetPlayerDeaths", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D"),
    ("GetPlayerMVPs", "client.dll", "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D"),
    ("GetPlayerMoney", "client.dll", "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 ? 0F 84"),
    ("GetPlayerVoiceVolume", "client.dll", "40 53 48 83 EC ? 48 8B 05 ? ? ? ? ? ? ? 48 8B 99"),
    ("SetPlayerVoiceVolume", "client.dll", "40 53 48 83 EC ? 48 8B 05 ? ? ? ? 0F 29 74 24"),
    ("GetMapsInCurrentMapGroup", "client.dll", "33 D2 E9 ? ? ? ? ? ? ? ? ? ? ? ? ? 40 53 55"),
    # materialsystem2.dll
    ("CreateMaterial", "materialsystem2.dll", "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 41 56 48 81 EC ? ? ? ? 48 8B 05 ? ? ? ? 48 8B F2"),
    # soundsystem.dll
    ("PlayVSnd", "soundsystem.dll", "48 89 5C 24 ? 48 89 74 24 ? 48 89 7C 24 ? 55 48 8D 6C 24 ? 48 81 EC ? ? ? ? 33 F6 C7 45 ? ? ? ? ? 4C 8B C1"),
    # scenesystem.dll
    ("CAnimatableSceneObjectDescRender", "scenesystem.dll", "48 8B C4 48 89 50 ? 48 89 48 ? 53 56"),
    ("DrawLightScene", "scenesystem.dll", "? ? ? ? F2 0F 10 42 ? F2 0F 11 41 ? 8B 42 ? 89 41 ? F2 0F 10 42 ? F2 0F 11 41 ? 8B 42 ? 89 41 ? 8B 42 ? 89 41 ? 8B 42"),
    ("DrawAggregateSceneObjectArray", "scenesystem.dll", "48 8B C4 48 89 50 ? 48 89 48 ? 55 53 56 57 41 54 41 55 41 56 41 57 48 8D A8 ? ? ? ? 48 81 EC ? ? ? ? 0F 29 70"),
    ("DrawAggregateSceneObject", "scenesystem.dll", "48 8B C4 4C 89 40 ? 48 89 50 ? 55 53 41 57"),
    ("SkyboxDrawArray", "scenesystem.dll", "45 85 C9 0F 8E ? ? ? ? 4C 8B DC"),
    ("GeneratePrimitives", "scenesystem.dll", "48 8B C4 48 89 58 ? 48 89 78 ? 55 48 8D 68 ? 48 81 EC ? ? ? ? 49 8B 58"),
    ("UpdateLightObject", "scenesystem.dll", "48 89 54 24 ? 55 57 41 56 48 83 EC"),
    ("ToneMapUpdate", "scenesystem.dll", "48 89 5C 24 ? 57 48 83 EC ? BF ? ? ? ? 48 8D 05"),
    # engine2.dll
    ("GetAspectRatio", "engine2.dll", "48 83 EC ? 48 8D 0D ? ? ? ? E8 ? ? ? ? 0F 57 C9"),
    ("IsInGame", "engine2.dll", "48 8B 05 ? ? ? ? 48 85 C0 74 ? 80 B8 ? ? ? ? 00 75 ? 83 B8 ? ? ? ? ? 7C"),
    ("IsConnected", "engine2.dll", "48 8B 05 ? ? ? ? 48 85 C0 74 ? 83 B8 ? ? ? ? ? 0F 9D C0"),
    ("RunCommand", "engine2.dll", "48 8B C4 48 89 58 ? 48 89 68 ? 48 89 70 ? 57 41 56 41 57 48 81 EC ? ? ? ? 0F 29 70 ? 41 0F B6 E9"),
    ("Engine_GetLevelName", "engine2.dll", "48 83 EC ? E8 ? ? ? ? 84 C0 74 ? 48 8D 05 ? ? ? ? 48 83 C4 ? C3 48 8B 0D ? ? ? ? 48 85 C9 74 ? 83 B9 ? ? ? ? ? 7C ? 48 8B 89 ? ? ? ? 48 8D 05 ? ? ? ? 48 85 C9 48 0F 45 C1 48 83 C4 ? C3 48 8D 05 ? ? ? ? 48 83 C4 ? C3"),
    ("Engine_GetLevelNameShort", "engine2.dll", "48 83 EC ? E8 ? ? ? ? 84 C0 74 ? 48 8D 05 ? ? ? ? 48 83 C4 ? C3 48 8B 0D ? ? ? ? 48 85 C9 74 ? 83 B9 ? ? ? ? ? 7C ? 48 8B 89 ? ? ? ? 48 8D 05 ? ? ? ? 48 85 C9 48 0F 45 C1 48 83 C4 ? C3 48 8D 05 ? ? ? ? 48 83 C4 ? C3 ? ? ? ? ? ? ? ? ? ? ? ? 48 8B 0D"),
    ("Connect", "engine2.dll", "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? 44 89 81"),
]

# Get existing names
existing = set(re.findall(r'name:\s*"([^"]+)"', db))

# Find closing ]; of CS2_PATTERNS array
# Look for the last ]; in the file
close_idx = db.rfind('];')
if close_idx == -1:
    print("ERROR: Could not find closing ];")
    exit(1)

# Build new entries
new_entries = []
added = 0
for name, module, needle in patterns:
    if name in existing:
        continue
    new_entries.append(f'    Pattern {{ name: "{name}", module: "{module}", needle: "{needle}", resolve: NONE, extra_off: 0, prototype: "" }},')
    added += 1

if not new_entries:
    print("No new patterns to add")
    exit(0)

# Insert before closing ];
insertion = "\n".join(new_entries) + "\n"
db = db[:close_idx] + insertion + db[close_idx:]

# Write back
with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)

print(f"Added {added} new patterns to database.rs")
print(f"Total patterns now: {len(existing) + added}")
