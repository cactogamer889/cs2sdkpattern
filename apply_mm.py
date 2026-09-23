import re

# 16 multimatch fixes from subagent 962d79ea (weapon_get_entity_index skipped - removed as dupe)
fixes = {
    "CalcViewmodel": "55 53 41 56 48 8B EC 48 83 EC 70 65 48 8B 04 25 58 00 00 00 8B 0D ? ? ? ? 41 BE 68 00 00 00 48 8B 1C C8 42 8B 04 33 39 05 01 68 02 02 0F 8F 43 07 00 00",
    "GetClientSystem": "4C 63 C3 0F 94 C2 49 C1 E0 02 FF 15 5C EA 89 01 8B 4F 14 48",
    "SetAttribute": "66 66 0F 1F 84 00 00 00 00 00 66 0F 6F C1 66 0F 76 01 44 0F 50 C0 45 85 C0 75 35 FF C2 48 83 C1 10 83 FA 01 72 E4 EB 3F 48 63 C1 41 8B 04 82 42 8D 0C 88 83 F9 08",
    "draw_overhead": "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D F5 06 32 02 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 41 B8 03 00 00 00 BA FF FF FF FF 0F 11 4C 24 47",
    "render_scope": "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D F5 06 32 02 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 41 B8 03 00 00 00 BA FF FF FF FF 0F 11 4C 24 47",
    "trace_bullet_data_init": "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 41 56 41 57 48 83 EC ? F2 0F 10 02 4D 8D 71 08 F2 0F 11 81 F8 1C 00 00 49 8B F1 8B",
    "GetSettingString": "40 53 48 83 EC 30 4C 8D 05 ? ? ? ? 48 8D 15 ? ? ? ? 48 8D 0D ? ? ? ? E8 ? ? ? ? 4C 8D 05 51 CA AE 00 48 8D 15 A2 92 FD FF 48 8D",
    "LaunchWarmupMap": "E9 2C FF FF FF CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC",
    "GetLocalController": "48 83 EC ? 83 F9 ? 75 ? 48 8B 0D ? ? ? ? 48 8D 54 24 ? ? ? ? FF 90 ? ? ? ? ? ? 48 63 C1 48 8D 0D ? ? ? ? ? ? ? ? 48 83 C4 ? C3 CC CC CC CC CC CC CC CC CC CC CC CC CC 48 83 EC 28 83 F9 FF 75 17 48 8B 0D 28 C4 BE 01",
    "GetTournamentTeamNameById": "48 89 5C 24 ? 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? 41 8B F8 A8 ? 0F 84 ? ? ? ? 48 8B 05 51 CD 5B 01 48 8D 0D D2 6A 24 01 48 85 C0 48 0F",
    "GetTournamentTeamFlagById": "48 89 5C 24 ? 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? 41 8B F8 A8 ? 0F 84 ? ? ? ? 48 8B 05 51 CD 5B 01 48 8D 0D D2 6A 24 01 48 85 C0 48 0F",
    "IsSessionActive": "48 83 EC ? 48 8B 0D ? ? ? ? ? ? ? FF 50 ? 48 85 C0 0F 95 C0 48 83 C4 ? C3 CC CC CC CC 48 89 5C 24 18 48 89 74 24 20 41 56",
    "ChangeTeammateColor": "48 83 EC ? 8B 0D ? ? ? ? 65 48 8B 04 25 ? ? ? ? BA ? ? ? ? ? ? ? ? ? ? ? 39 05 93 67 31 02 7F 21 48 8D 05 D2 71 16 02 48 89 05",
    "IsFakePlayer": "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 03 0F 84 90 00 00 00 48 83 3D A2 F8 57 01 00 0F",
    "GetPlayerMoney": "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 ? 0F 84 90 00 00 00 48 83 3D A2 F8 57 01 00 0F 84 82 00",
}

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

count = 0
for name, needle in fixes.items():
    pat = re.compile(r'(name:\s*"' + re.escape(name) + r'"[^\n]*?needle:\s*")([^"]+)(")')
    if pat.search(db):
        db = pat.sub(lambda m: m.group(1) + needle + m.group(3), db, count=1)
        count += 1
        print(f"  OK: {name}")
    else:
        print(f"  MISSING: {name}")

with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)

print(f"\nApplied {count}/16 multimatch fixes")
