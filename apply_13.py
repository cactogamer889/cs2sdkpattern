"""Apply 13 new patterns from subagent results."""
import re

fixes = {
    "prediction_setup_move": "48 89 5C 24 18 55 56 57 41 54 41 55 41 56 41 57 48 83 EC 70 48 8D 05 ?? ?? ?? ?? 48 C7 44 24 38 B4 02 00 00",
    "prediction_process_movement": "40 53 56 48 83 EC 58 48 89 6C 24 50 49 8B F0 48 89 7C 24 48 48 8B EA 48 8B F9 E8 91 FD 18 00 48 83 7F 38 00",
    "prediction_finish_move": "C2 00 00 CC CC CC CC CC CC CC CC CC CC CC CC CC 48 8B C4 48 89 50 10 48 89 48 08 53 56 57 48 81 EC B0 00 00 00",
    "prediction_player": "48 8B C4 89 50 10 48 89 48 08 55 53 56 57 41 56 48 8D A8 18 FF FF FF 48 81 EC C0 01 00 00 4C 89 60 D0",
    "simulation_player": "4C 8B DC 49 89 5B 08 49 89 6B 10 49 89 73 18 57 48 83 EC 60 49 C7 43 C0 69 01 00 00 48 8D 05 ?? ?? ?? ??",
    "dynamic_light_manager": "48 83 EC 28 48 8D 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? E8 E9 81 28 00 48 8D 05 ?? ?? ?? ?? 48 89 05 ?? ?? ?? ??",
    "Spawner_PerTickOrchestrator": "48 8B C4 55 41 56 48 8D 68 98 48 81 EC 58 01 00 00 48 89 58 08 45 33 F6 48 89 70 10 48 8B F1 48 8B 0D ?? ?? ?? ??",
    "SpectatorInput": "48 89 5C 24 10 55 56 57 41 56 41 57 48 8B EC 48 83 EC 60 48 8B 01 41 8B F0 48 8B DA 48 8B F9 FF 90 F0 00 00 00",
    "remove_entity": "48 83 EC 28 48 85 C9 0F 84 A7 00 00 00 48 8B 51 10 8B 42 30 0F BA E0 0B 73 07 C1 E8 06 24 01 EB 26",
    "PooGetEntityList": "88 54 24 10 53 56 57 41 56 48 83 EC 48 0F B6 F2 48 8B F9 84 D2 74 08 8B 89 68 02 00 00 EB 06 8B 89 6C 02 00 00",
    "FireEventClientSide": "40 53 57 41 54 41 55 48 83 EC 38 48 8B 05 ?? ?? ?? ?? 45 0F B6 E8 48 8B FA 4C 8B E1 80 78 58 00",
}

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

count = 0
for name, needle in fixes.items():
    # Find the needle field for this pattern name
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
