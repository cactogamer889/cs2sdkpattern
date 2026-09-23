import re

fixes = {
    "AnimGraphRebuild": "89 54 24 10 48 89 4C 24 08 55 57 41 54 41 55 41",
    "GlobalLightUpdateState": "4C 8B DC 57 48 81 EC C0 00 00 00 48",
    "Spawner_PerTickOrchestrator": "4C 8B DC 55 53 49 8D AB 68 FF FF FF",
    "TraceShape": "48 89 54 24 10 48 89 4C 24 08 55 53 56 57 41 54 41 56 41 57 48 8D AC 24 F0 DB FF FF",
}

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

for name, needle in fixes.items():
    # multiline-aware: name ... needle possibly across lines
    pat = re.compile(r'(name:\s*"' + re.escape(name) + r'",(?:(?!\},).)*?needle:\s*")([^"]+)(")', re.S)
    m = pat.search(db)
    if m:
        if m.group(2) == needle:
            print(f"  ALREADY: {name}")
            continue
        db = pat.sub(lambda x: x.group(1) + needle + x.group(3), db, count=1)
        print(f"  OK: {name}")
    else:
        print(f"  MISSING: {name}")

with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)
print("done")
