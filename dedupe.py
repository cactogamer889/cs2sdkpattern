import re

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

# Remove stale n=0 TWIN entries (keep the n=1 twin identified by rescan)
removals = [
    # (raw name to remove, distinguishing needle fragment that marks the STALE copy)
    ("CClient_SendMovePacket", None),                     # stale twin; keep SendMovePacket (n=1)
    ("CSceneAnimatableObject_GeneratePrimitives", None),  # stale twin; keep GeneratePrimitives (n=1)
    ("CGameRules_TerminateRound", None),                  # stale twin; keep CCSGameRules_TerminateRound (n=1)
]
count = 0
for raw, _ in removals:
    # single-line entry
    db, n = re.subn(r'\n\s*Pattern \{ name: "' + re.escape(raw) + r'".*?\},', '', db, count=1)
    if n == 0:
        # multiline entry
        db, n = re.subn(r'\n\s*Pattern \{\s*name:\s*"' + re.escape(raw) + r'".*?\n\s*\},', '', db, count=1, flags=re.S)
    count += n
    print(f"removed {raw}: {n}")

# SceneSystem_Thread duplicate: remove the STALE one (contains trailing '49 8B' before closing)
# find both entries
entries = list(re.finditer(r'\n\s*Pattern \{[^\n]*name:\s*"SceneSystem_Thread_RenderSceneDrawList".*?\n?\s*\},', db, re.S))
print(f"SceneSystem_Thread entries: {len(entries)}")
for e in entries:
    txt = e.group(0)
    if '48 8D 6C 24 E0 48 81 EC 20 01 00 00 49 8B' in txt:  # stale n=0 variant (with 49 8B tail)
        db = db.replace(txt, '', 1)
        count += 1
        print("removed stale SceneSystem_Thread copy")
        break

# GetReachableDataCenters: module engine2 -> client.dll (needle is client-verified)
db, n = re.subn(r'(name:\s*"GetReachableDataCenters"[^\n]*?module:\s*")engine2\.dll(")', r'\1client.dll\2', db, count=1)
print(f"GetReachableDataCenters module->client: {n}")

with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)
print(f"total changes: {count + n}")
