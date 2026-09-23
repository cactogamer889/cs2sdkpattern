import re

fixes = {
    # currently failing -> n=1 on new file
    "OnVoteResult": "48 89 5C 24 08 48 89 74 24 20 55 57 41 56 48 8B EC 48 83 EC ? 48 8B 02 48 8B F1 48 8B CA 48 8B FA FF 50 08 48 8D 15 ?",
    "ThirdPersonReset": "40 53 48 83 EC ? 48 8D 1D A3 24 B2 01 48 8B D3 48 8D 4C 24 30 FF 15 ED 67 A1 01 8B 08 89 0D B5 5A 42 02 48 89 1D B6 5A",
    "QueuePostDataUpdates": "48 89 5C 24 08 48 89 74 24 10 57 48 83 EC ? 80 B9 62 0C 00 00 ? 49 8B D8 8B FA 48 8B F1 74 ? 85 D2 74 ? 48 81 C1 ?",
    "PerformBatchedInvalidatePhysicsRecursive": "40 53 48 81 EC ? ? ? ? 84 C9 74 ? BB 01 00 00 00 F0 0F C1 1D ? ? ? ? FF C3 83 FB ? 0F 85 ? ? ? ? 48 8D 0D",
    "C_CSWeaponBaseGun_GetSpread": "48 89 5C 24 10 55 56 57 48 81 EC ? ? ? ? 44 0F 29 84 24 80 00 00 00 49 8B F0 48 8B EA 48 8B F9 E8 ? ? ? ? 48 8B",
    "RemoveLegs": "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D 05 28 48 02 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 BA FF FF FF FF 45 33 C0 0F 11 4C 24 47 0F 11 44 24 57 49 89 43 B0 49 89 43 B8 49 89 43 C0 49 89 43 C8 49 89 43 D0 41 88 43 E8 49 89 43 E0 66 41 89 43 D8 E8 21 0D 8C 01 48",
    "BuildTemplateMaterialFromFile": "48 85 C9 0F 84 ? ? ? ? 48 8B C4 55 53 56 48 8D A8 D8 FE FF FF 48 81 EC ? ? ? ? F7 02 FF FF FF 3F 48 8B DA 48 8B",
    "RegenerateWeaponSkin_v2": "48 83 EC ? 80 64 24 38 ? 48 8D 05 90 D1 78 00 48 89 44 24 30 4C 8D 0D BC BF A1 01 0F 57 C0 48 8D 44 24 40 0F 11 44 24",
    "SpectatorInput": "48 89 5C 24 10 55 56 57 41 56 41 57 48 8B EC 48 83 EC ? 48 8B 01 41 8B F0 48 8B DA 48 8B F9 FF 90 F0 00 00 00 85 C0 0F",
    "find_hud_element": "48 89 5C 24 10 57 48 83 EC ? 48 8B 1D ? ? ? ? 48 8B F9 48 85 DB 0F 84 ? ? ? ? 48 8B 41 38 48 8D 0D ? ? ? ?",
    "update_fov_sensitivity": "48 89 5C 24 08 48 89 74 24 10 48 89 7C 24 18 55 41 56 41 57 48 8D AC 24 60 ED FF FF B8 A0 13 00 00 E8 ? ? ? ? 48 2B",
    "GetSettingString": "40 53 48 83 EC ? 48 8D 4C 24 30 E8 ? ? ? ? 48 8B 54 24 40 48 8D 44 24 48 48 85 D2 48 0F 45 C2 48 8B 40 08 48 85 C0",
    # server.dll
    "GameSystem_Think_CheckSteamBan": "40 56 57 41 56 41 57 48 83 EC ? 48 8B 02 48 8B F9 48 8B CA 4C 8B F2 FF 50 08 33 C9 48 8B F0 E8 ? ? ? ? 33 D2 48 8D",
    # tighten/dedupe: distinguish tournament twins + GetLocalController n=2->1
    "GetTournamentTeamNameById": "48 89 5C 24 08 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 05 41 8B F8 A8 01 0F 84 82 00 00 00 48 8B 05 ? ? ? ? 48",
    "GetTournamentTeamFlagById": "48 89 5C 24 08 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 05 41 8B F8 A8 01 0F 84 81 00 00 00 48 8B 05 ? ? ? ? 48",
    "GetLocalController": "48 83 EC ? 83 F9 ? 75 ? 48 8B 0D 48 C4 BE 01 48 8D 54 24 30 48 8B 01 FF 90 10 03 00 00 8B 08 48 63 C1 48 8D 0D FE 8B",
}

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

count = 0
for name, needle in fixes.items():
    pat = re.compile(r'(name:\s*"' + re.escape(name) + r'",(?:(?!\},).)*?needle:\s*")([^"]+)(")', re.S)
    if pat.search(db):
        db = pat.sub(lambda x: x.group(1) + needle + x.group(3), db, count=1)
        count += 1
        print(f"  OK: {name}")
    else:
        print(f"  MISSING: {name}")

with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)
print(f"\nApplied {count}/16")
