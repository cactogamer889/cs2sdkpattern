import re

fixes = [
    ("Engine_NetworkGameClient_SetSignonState", "engine2.dll", "44 89 44 24 18 89 54 24 10 55 53 56 57 41 55 41 56 41 57 48 8D 6C 24 D9 48 81 EC D0 00 00 00 44 8B B1 30 02 00 00 33 DB"),
    ("GetConfirmedMatchPlayerCount", "client.dll", "48 8B 05 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? 48 85 C0 48 0F 45 C8 48 83 C1 18 E9 ?? ?? ?? ??"),
    ("GetHostSteamId", "client.dll", "40 53 48 83 EC 20 48 8B 0D ?? ?? ?? ?? 48 8B 01 FF 50 78 48 8B 0D ?? ?? ?? ?? 48 8B D8 48 8B 11 FF 52 78 48 85 C0 74 33"),
    ("GetReachableDataCenters", "client.dll", "48 89 54 24 10 53 55 56 57 41 54 41 57 48 81 EC 68 02 00 00 48 8B F9 48 8B F2 B9 1C 00 00 00 FF 15 ?? ?? ?? ?? 48 85 C0"),
    ("IsPartyMember", "client.dll", "48 89 5C 24 08 57 48 83 EC 20 48 85 D2 74 69 48 8B CA FF 15 ?? ?? ?? ?? 48 8B 0D ?? ?? ?? ?? 48 8B F8 48 8B 11 FF 52 78"),
    ("SendMovePacket", "engine2.dll", "40 55 53 41 56 48 8D 6C 24 F0 48 81 EC 10 01 00 00 4C 8B F1 C7 44 24 20 FF FF FF FF 33 C0 45 33 C9 48 89 81 90 CF 2C 00 41 B8 00 20 00 00"),
    ("SetSettingString", "client.dll", "48 89 74 24 10 57 48 81 EC 50 01 00 00 48 8D 4C 24 20 49 8B F8 48 8B F2 E8 ?? ?? ?? ?? 4C 8B 44 24 30 48 8D 44 24 38 4D"),
    ("CAnimatableSceneObjectDescRender", "scenesystem.dll", "48 89 5C 24 10 55 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 A0 FE FF FF 48 81 EC 60 02 00 00 4C 8B E9 48 8B FA 48 8B CA"),
    ("DrawAggeregateObject", "scenesystem.dll", "48 8B C4 44 89 48 20 48 89 48 08 55 53 48 8D A8 D8 FE FF FF 48 81 EC 18 02 00 00 48 89 70 E8 41 8B D8 48 89 78 E0 8B FA"),
    ("GeneratePrimitives", "scenesystem.dll", "4C 89 4C 24 20 55 56 41 55 41 56 48 81 EC 78 01 00 00 48 83 BA 10 01 00 00 00 49 8B E8 49 8B 70 30 4C 8B F2 48 89 74 24"),
    ("SceneSystem_Thread_RenderSceneDrawList", "scenesystem.dll", "48 89 5C 24 10 4C 89 44 24 18 48 89 4C 24 08 55 56 57 41 54 41 55 41 56 41 57 48 8D 6C 24 E0 48 81 EC 20 01 00 00 49 8B"),
    ("ToneMapUpdate", "scenesystem.dll", "48 89 5C 24 08 57 48 83 EC 20 48 8B FA 48 8D 0D ?? ?? ?? ?? B2 01 FF 15 ?? ?? ?? ?? 84 C0 74 72 48 8B 05 ?? ?? ?? ?? BA"),
    ("filesystem_close", "filesystem_stdio.dll", "48 89 54 24 10 53 55 57 48 81 EC A0 00 00 00 48 8D 05 ?? ?? ?? ?? 48 C7 44 24 48 94 0D 00 00 48 89 44 24 40 4C 8D 44 24"),
    ("pNetworkSystem", "networksystem.dll", "40 55 53 57 41 54 41 55 41 57 48 8D AC 24 98 FC FF FF 48 81 EC 68 04 00 00 4C 8B E9 48 8D 0D ?? ?? ?? ??"),
    ("GetResourceView", "rendersystemdx11.dll", "48 89 5C 24 10 48 89 74 24 18 48 89 7C 24 20 48 89 4C 24 08 55 41 54 41 55 41 56 41 57 48 8D 6C 24 E0 48 81 EC 20 01 00 00 33 FF 4D 0F BE F8 89 7D 50 45 0F B6 E1 4C 8B 2D B3 0A"),
    ("i_cvar_48895C24", "tier0.dll", "E9 8B 63 1A 00 CC CC CC CC CC CC CC CC CC CC CC"),
]

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

count = 0
for name, module, needle in fixes:
    # Try matching by name regardless of module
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
