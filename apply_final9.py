import re

fixes = {
    "CHLTVClient_SetSignonState": "44 89 44 24 18 89 54 24 10 55 53 56 57 41 55 41 56 41 57 48 8D 6C 24 D9 48 81 EC ? ? ? ? 44 8B B1 30 02 00 00 33 DB",
    "CNetworkGameClient_ProcessServerInfo": "48 89 5C 24 08 57 48 83 EC ? 48 8B FA 48 8B D9 8B 0D ? ? ? ? BA 02 00 00 00 FF 15 ? ? ? ? 84 C0 74 18 8B 0D ? ? ? ?",
    "CCSPlayer_MovementServices_CheckJumpButton": "40 55 48 8D AC 24 70 FD FF FF 48 81 EC ? ? ? ? F2 0F 10 05 ? ? ? ? 48 8D 05 ? ? ? ? 33 D2 48 89 45 E0 F2 0F 11 45 2C",
    "SetDynamicAttributeValue_raw": "48 89 6C 24 20 57 41 56 41 57 48 81 EC ? ? ? ? 48 8B FA C7 44 24 20 ? ? ? ? 4D 8B F8 4C 8D 0D ? ? ? ? 48 8B E9 4C 8D 05 ? ? ? ? 33 D2 48 8B 4F 18 E8 ? ? ? ? 4C 8B F0 48 85 C0 0F 84 ? ? ? ? 48 8B 55 20 48 89 9C 24 C0 00 00 00 0F 29 B4 24 90 00 00 00 48 89 B4 24 D0 00 00 00 48 85 D2 74 35 0F B7 4A 02 48 8D 5A 04 0F B6 F1 48 C1 E6 04 48 03 F3 48 3B DE 73 1E 90 48 8B 07 48 8B CF FF 10 66 39 03 74 0B 48 83 C3 ? 48 3B DE 72 EA EB 05 48 85 DB 75 23 48 8B CD",
    "pSoundChannels": "40 53 55 56 48 83 EC ? 80 B9 C0 04 00 00 ? 49 8B E8 8B F2 48 8B D9 75 17 C6 81 C0 04 00 00 ? 48 8B 05 ? ? ? ? 8B 49 30",
    "GameSystem_Think_CheckSteamBan": "48 89 54 24 10 55 53 57 41 54 41 55 48 8D 6C 24 C9 48 81 EC ? ? ? ? 48 8B 02 48 8B F9 48 8B CA 4C 8B EA FF 50 08 48 8B C8",
}

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

count = 0
for name, needle in fixes.items():
    pat = re.compile(r'(name:\s*"' + re.escape(name) + r'",(?:(?!\},).)*?needle:\s*")([^"]+)(")', re.S)
    if pat.search(db):
        db = pat.sub(lambda x: x.group(1) + needle + x.group(3), db, count=1)
        count += 1
        print(f"OK: {name}")
    else:
        print(f"MISSING: {name}")

# New entry: TraceBullet on server.dll (client copy has no bytes in this build)
if 'name: "TraceBullet"' not in db:
    entry = '    Pattern { name: "TraceBullet", module: "server.dll", needle: "50 48 8B CF 48 89 5C 24 20 E8 ? ? ? ? F3 41 0F 10 56 FC 48 8D 4D D0 48 8B 7D 80 48 8B D6 0F 5A D2 E8 ? ? ? ? 41 B9 01 00 00 00", resolve: NONE, extra_off: 0, prototype: "" },\n'
    idx = db.rfind('];')
    db = db[:idx] + entry + db[idx:]
    count += 1
    print("ADDED: TraceBullet (server.dll)")

with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)
print(f"total: {count}")
