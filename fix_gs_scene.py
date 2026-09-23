import re

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

# 1) GameSystem: swap to 72a4fc68 needle (n=1 on server.dll disk)
gs_new = "48 89 54 24 10 55 53 57 41 54 41 55 48 8D 6C 24 C9 48 81 EC B0 00 00 00"
pat = re.compile(r'(name:\s*"GameSystem_Think_CheckSteamBan",(?:(?!\},).)*?needle:\s*")([^"]+)(")', re.S)
db, n1 = pat.subn(lambda x: x.group(1) + gs_new + x.group(3), db, count=1)
print("GameSystem swap:", n1)

# 2) SceneSystem_Thread: dump both copies, remove the n=0 one (file-verify)
import os
scene = open(r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64\scenesystem.dll', 'rb').read()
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

copies = list(re.finditer(r'Pattern \{(?:(?!\},).)*?name:\s*"SceneSystem_Thread_RenderSceneDrawList",(?:(?!\},).)*?needle:\s*"([^"]+)"(?:(?!\},).)*?\},', db, re.S))
print(f"SceneSystem copies: {len(copies)}")
for i, m in enumerate(copies):
    nn = len(build(m.group(1)).findall(scene))
    print(f"  copy{i}: file n={nn} needle={m.group(1)[:60]}...")
# remove n=0 copies (keep the last n>=1)
good = [m for m in copies if len(build(m.group(1)).findall(scene)) >= 1]
print("good copies:", len(good))
if len(copies) > 1 and good:
    # remove all but the LAST good one
    keep = good[-1]
    # remove from last to first to keep offsets valid
    for m in reversed(copies):
        if m.group(0) != keep.group(0):
            txt = m.group(0)
            # include preceding newline
            idx = db.find(txt)
            if idx > 0 and db[idx-1] == '\n':
                idx -= 1
            db = db[:idx] + db[idx+len(txt)+1:] if db[idx:idx+1] == '\n' else db[:idx] + db[idx+len(txt):]
            print(f"  removed copy with needle {txt[txt.find('needle'):txt.find('needle')+50]}")

# 3) materialsystem x3 n=0 on disk: revert is pointless (old also broken) — leave new ones, mark for re-derivation

with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)
print("done")
