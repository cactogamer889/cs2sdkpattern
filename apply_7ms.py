import re

fixes = {
    "GetVertexShaderInputSignature": "48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 56 48 83 EC 30 f6 41 0b 01 4C 8B F1",
    "LoadShadersAndSetupModes": "44 89 44 24 18 48 89 54 24 10 53 55 56 41 55 48 81 EC 88 00 00 00 4C 8B E9 48 C7 44 24 60",
    "FindOrCreateStaticComboData_CacheGate": "44 89 4C 24 20 4C 89 44 24 18 53 55 56 57 41 55 41 57 48 83 EC 28 4C 8B BC 24 88 00 00 00",
    "InitGfxObjects": "40 55 53 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 A8 FE FF FF 48 81 EC 58 02 00 00",
    "RenderViewLayer_Dispatch": "48 8B C4 48 89 48 08 55 53 56 57 41 54 41 55 41 56 41 57 48 8D A8 A8 FE FF FF 48 81 EC 18 02 00 00",
    "ProcessMessages": "40 55 53 56 57 41 54 41 55 41 56 41 57 48 8D 6C 24 E1 48 81 EC D8 00 00 00 48 8B F9",
    "SendNetMessage": "48 89 5C 24 10 48 89 6C 24 18 56 57 41 56 48 83 EC 40 41 0F B6 F0",
}

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

count = 0
for name, needle in fixes.items():
    pat = re.compile(r'(name:\s*"' + re.escape(name) + r'",(?:(?!\},).)*?needle:\s*")([^"]+)(")', re.S)
    if pat.search(db):
        db = pat.sub(lambda x: x.group(1) + needle + x.group(3), db, count=1)
        count += 1
        print(f"  OK: {name}")
    else:
        print(f"  MISSING: {name}")

with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)
print(f"Applied {count}/7")
