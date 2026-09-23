import re, os

def build(needle):
    parts = []
    for t in needle.split():
        if t == '?':
            parts.append(b'.')
        elif t == '??':
            parts.append(b'..')
        else:
            parts.append(re.escape(bytes([int(t, 16)])))
    return re.compile(b''.join(parts))

# 1) ground-truth: GameSystem needle currently in DB vs server.dll
server = open(r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\server.dll', 'rb').read()
gs = "40 56 57 41 56 41 57 48 83 EC ? 48 8B 02 48 8B F9 48 8B CA 4C 8B F2 FF 50 08 33 C9 48 8B F0 E8 ? ? ? ? 33 D2 48 8D"
print('GameSystem(raw23) vs server.dll:', len(build(gs).findall(server)))
gs2 = "48 89 54 24 10 55 53 57 41 54 41 55 48 8D 6C 24 C9 48 81 EC B0 00 00 00"
print('GameSystem(72a4fc68) vs server.dll:', len(build(gs2).findall(server)))

# 2) apply missing with RAW names
DIR1 = r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64'
DIR2 = r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64'
fixes = {
    "CCSGOHudVote_OnVoteResult": ("client.dll", "48 89 5C 24 08 48 89 74 24 20 55 57 41 56 48 8B EC 48 83 EC ? 48 8B 02 48 8B F1 48 8B CA 48 8B FA FF 50 08 48 8D 15 ?", "client.dll"),
    "CCSPlayer_ThirdPersonReset": ("client.dll", "40 53 48 83 EC ? 48 8D 1D A3 24 B2 01 48 8B D3 48 8D 4C 24 30 FF 15 ED 67 A1 01 8B 08 89 0D B5 5A 42 02 48 89 1D B6 5A", "client.dll"),
    "CEntitySystem_QueuePostDataUpdates": ("client.dll", "48 89 5C 24 08 48 89 74 24 10 57 48 83 EC ? 80 B9 62 0C 00 00 ? 49 8B D8 8B FA 48 8B F1 74 ? 85 D2 74 ? 48 81 C1 ?", "client.dll"),
    "CGameSceneNode_PerformBatchedInvalidatePhysicsRecursive": ("client.dll", "40 53 48 81 EC ? ? ? ? 84 C9 74 ? BB 01 00 00 00 F0 0F C1 1D ? ? ? ? FF C3 83 FB ? 0F 85 ? ? ? ? 48 8D 0D", "client.dll"),
    "CS2ItemEditor_BuildTemplateMaterialFromFile": ("client.dll", "48 85 C9 0F 84 ? ? ? ? 48 8B C4 55 53 56 48 8D A8 D8 FE FF FF 48 81 EC ? ? ? ? F7 02 FF FF FF 3F 48 8B DA 48 8B", "client.dll"),
    "CMaterial2_GetVertexShaderInputSignature": ("materialsystem2.dll", "48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 56 48 83 EC 30 f6 41 0b 01 4C 8B F1", "materialsystem2.dll"),
    "CMaterial2_LoadShadersAndSetupModes": ("materialsystem2.dll", "44 89 44 24 18 48 89 54 24 10 53 55 56 41 55 48 81 EC 88 00 00 00 4C 8B E9 48 C7 44 24 60", "materialsystem2.dll"),
    "CVfxProgramData_FindOrCreateStaticComboData_CacheGate": ("materialsystem2.dll", "44 89 4C 24 20 4C 89 44 24 18 53 55 56 57 41 55 41 57 48 83 EC 28 4C 8B BC 24 88 00 00 00", "materialsystem2.dll"),
    "CNetChan_ProcessMessages": ("networksystem.dll", "40 55 53 56 57 41 54 41 55 41 56 41 57 48 8D 6C 24 E1 48 81 EC D8 00 00 00 48 8B F9", "networksystem.dll"),
    "CNetChan_SendNetMessage": ("networksystem.dll", "48 89 5C 24 10 48 89 6C 24 18 56 57 41 56 48 83 EC 40 41 0F B6 F0", "networksystem.dll"),
    "CSceneSystem_InitGfxObjects": ("scenesystem.dll", "40 55 53 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 A8 FE FF FF 48 81 EC 58 02 00 00", "scenesystem.dll"),
    "CSceneSystem_RenderViewLayer_Dispatch": ("scenesystem.dll", "48 8B C4 48 89 48 08 55 53 56 57 41 54 41 55 41 56 41 57 48 8D A8 A8 FE FF FF 48 81 EC 18 02 00 00", "scenesystem.dll"),
}

def dll_path(name):
    for d in (DIR1, DIR2):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p

cache = {}
with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

count = 0
for raw, (mod, needle, _) in fixes.items():
    path = dll_path(mod)
    if mod not in cache:
        cache[mod] = open(path, 'rb').read()
    n = len(build(needle).findall(cache[mod]))
    pat = re.compile(r'(name:\s*"' + re.escape(raw) + r'",(?:(?!\},).)*?needle:\s*")([^"]+)(")', re.S)
    if pat.search(db):
        db = pat.sub(lambda x: x.group(1) + needle + x.group(3), db, count=1)
        count += 1
        print(f"APPLIED {raw} (file n={n})")
    else:
        print(f"MISSING {raw} (file n={n})")

# remove stale SceneSystem_Thread copy (multiline entry at ~line1432 with old needle)
m = re.search(r'\n\s*Pattern \{\s*\n\s*name:\s*"SceneSystem_Thread_RenderSceneDrawList",(?:(?!\},).)*?\n\s*\},', db, re.S)
if m and '48 8D 6C 24 E0 48 81 EC 20 01 00 00 49 8B' in m.group(0):
    db = db.replace(m.group(0), '', 1)
    print("REMOVED stale SceneSystem_Thread copy")
elif m:
    print("SceneSystem multiline copy:", 'has49_8B=' + str('49 8B' in m.group(0)))

with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)
print(f"total applied: {count}")
