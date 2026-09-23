import re

fixes = {
    "AddNametagEntity": "48 89 5C 24 ?? 48 89 74 24 ?? 57 48 83 EC 20 65 48 8B 04 25 ?? 00 00 00 48 8D 35 ?? 5A 42 02 8B 0D ?? 59 6F 02",
    "C_CSWeaponBaseGun_GetSpread": "40 55 53 56 57 48 8B EC 48 83 EC 58 48 8D 05 ?? C0 A8 01",
    "C_EconEntity_BuildLegacyWeaponSkinMaterial": "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D ?? 66 41 02",
    "HandleEntityList": "48 89 5C 24 ?? 48 89 6C 24 ?? 48 89 74 24 ?? 57 48 83 EC 30 45 8B 08 49 8B F8",
    "WeaponUpdateMesh": "48 83 EC 58 83 F9 01 0F 85 C1 01 00 00 48 89 5C 24 ??",
    "WeaponUpdateSkin": "48 89 5C 24 ?? 48 89 7C 24 ?? 55 48 8B EC 48 83 EC 30 E8 49 F9 FF FF 48 8D 05 ?? B5 FF FF",
    "draw_legs": "4C 8B DC 55 53 56 57 41 57 49 8D AB ?? FB FF FF",
    "GlobalLightUpdateState": "4C 8B DC 57 48 81 EC C0 00 00 00 48 8B 05 ?? E3 A2 01",
    "ShouldShowHudElements": "48 89 5C 24 ?? 55 48 8B EC 48 83 EC 40 48 8D 05 ?? D7 FF FF",
    "ForceButtonsDown": "40 57 41 56 48 83 EC 58 83 BA ?? ?? ?? ?? 03 48 8B FA",
    "GetSessionSettings": "48 89 5C 24 ?? 55 48 8B EC 48 83 EC 30 48 8D 05 ?? 46 FB FF",
    "SendMovePacket": "40 55 53 41 56 48 8D 6C 24 ?? 48 81 EC 10 01 00 00 4C 8B F1 C7 44 24 ?? ?? ?? ?? FF",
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
