import re

fixes = {
    "AnimGraphRebuild": "89 54 24 10 48 89 4C 24 08 55 57 41 54 41 55 41 57 48 8D AC 24 90 B3 FC FF B8 70 4D 03 00 E8 ? ? ? ? 48 2B E0 4C 8B E9 48 C7 44 24 60 CA 01 00 00",
    "AutowallInit": "40 53 48 83 EC 20 48 8B D9 48 81 C1 E8 0D 00 00 E8 ? ? ? ? 48 8B CB E8 ? ? ? ? 48 8B CB E8 ? ? ? ? 48 8B 8B 30 03 00 00 48 8B 01 FF 50 70",
    "AutowallTraceData": "48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 57 48 81 EC F0 04 00 00 49 8B F0 48 8B EA 44 8B C1 33 D2 B9 FF FF 1F 00 49 8B F9 FF 15 ? ? ? ?",
    "AutowallTracePos": "40 55 56 41 54 41 55 41 57 48 8B EC 48 83 EC 70 48 8B F1 4C 8B FA 48 81 C1 00 06 00 00 E8 ? ? ? ? 49 8B D7 48 8B CE E8 ? ? ? ? 48 8B 4E 10",
    "ClipRayToEntity": "48 8B C4 48 89 58 18 55 56 57 41 54 41 56 48 83 EC 60 48 89 50 08 45 8B F1 48 8D B1 28 21 00 00 4D 8B E0 48 8B DA 48 8B F9 48 85 D2 74 ? 4C 8B C6",
    "RemoveLegs": "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D 05 28 48 02 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 BA FF FF FF FF 45 33 C0 0F 11 4C 24 47 0F 11 44 24 57 49 89 43 B0 49 89 43 B8 49 89 43 C0 49 89 43 C8 49 89 43 D0 41 88 43 E8 49 89 43 E0 66 41 89 43 D8 E8 01 0D 8C 01 48 8D 44 24 30",
    "Spawner_PerTickOrchestrator": "48 8B C4 55 48 8D 68 A1 48 81 EC D0 00 00 00 48 89 58 08 48 8B D9 48 89 70 18 48 8D 4D F7 48 89 78 F0 48 8B FA 4C 89 70 E8 E8 ? ? ? ? 48 8D 05 83 8C 6E 01",
    "SpectatorInput": "48 89 5C 24 10 55 56 57 41 56 41 57 48 8B EC 48 83 EC 60 48 8B 01 41 8B F0 48 8B DA 48 8B F9 FF 90 F0 00 00 00 85 C0 0F 84 ? ? ? ? 48 8D 55 30",
    "TracePlayerBBox": "48 89 5C 24 20 55 57 41 54 41 56 41 57 48 8B EC 48 83 EC 30 4C 8B F2 48 8B D9 E8 ? ? ? ? 48 8D 05 ? ? ? ? 48 C7 45 F0 62 1C 1B C6 45 33 C0",
    "cgametracemanager_48895424": "48 89 54 24 10 48 89 4C 24 08 55 53 56 57 41 54 41 56 41 57 48 8D AC 24 F0 DB FF FF B8 10 25 00 00 E8 ? ? ? ? 48 2B E0 48 8D 05 ? ? ? ?",
    "get_spread": "48 63 91 00 1A 00 00 48 8B 81 88 03 00 00 85 D2 78 ? 48 83 FA 02 73 ? F3 0F 10 84 90 48 07 00 00 C3 F3 0F 10 80 48 07 00 00 C3 CC CC CC CC CC",
    "set_voice_data": "48 89 5C 24 08 48 89 74 24 10 48 89 7C 24 18 55 41 54 41 55 41 56 41 57 48 8D AC 24 A0 CF FF FF B8 60 31 00 00 E8 ? ? ? ? 48 2B E0 4C 8B B5 B0 30 00 00",
    "trace_ray": "48 89 54 24 10 48 89 4C 24 08 55 53 56 57 41 54 41 56 41 57 48 8D AC 24 F0 DB FF FF B8 10 25 00 00 E8 ? ? ? ? 48 2B E0 48 8D 05 ? ? ? ?",
    "RegenerateWeaponSkin_v2": "40 55 53 41 57 48 8D AC 24 F0 FB FF FF 48 81 EC 10 05 00 00 4C 8B F9 48 8B DA 48 8B 0D ? ? ? ? 48 85 C9 0F 84 ? ? ? ? 48 8B 05 ? ? ? ?",
    "HandleEntityList": "E8 ? ? ? ? 84 C0 74 ? 48 8B 0D ? ? ? ? 48 8B 01 FF 90 00 01 00 00 84 C0 74 ? 48 8B 0D ? ? ? ? 48 8B 01 33 D2 41 B1 01 4C 8D 84 24 80 01 00 00",
    "PooGetEntityList": "48 83 EC 28 48 8D 15 3D 8E A6 01 48 8D 0D BE 80 16 02 FF 15 A0 65 A5 01 48 8B 05 F9 76 31 02 48 8D 15 22 8E A6 01 48 89 05 AB 80 16 02 48 8D 0D BC 80 16 02",
    "FireEventClientSide": "40 53 57 41 54 41 55 48 83 EC 38 48 8B 05 ? ? ? ? 45 0F B6 E8 48 8B FA 4C 8B E1 80 78 58 00 74 ? 48 8B 02 48 8B CA FF 50 08 48 8B D0 48 8D 0D ? ? ? ?",
}

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

count = 0
for name, needle in fixes.items():
    pattern = re.compile(r'(name:\s*"' + re.escape(name) + r'"[^\n]*?needle:\s*")([^"]+)(")')
    if pattern.search(db):
        db = pattern.sub(lambda m: m.group(1) + needle + m.group(3), db, count=1)
        count += 1
        print(f"  UPDATED: {name}")
    else:
        print(f"  NOT FOUND: {name}")

with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)

print(f"\nUpdated {count} patterns")
