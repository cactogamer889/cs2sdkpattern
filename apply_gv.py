import re

needle = "48 89 5C 24 08 48 89 6C 24 10 48 89 74 24 18 48 89 7C 24 20 41 56 48 83 ?? 30 4C 8B 1D ?? ?? ?? ?? 4C 8B F1 41 F6 83 30"

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

pat = re.compile(r'(name:\s*"CMaterial2_GetVertexShaderInputSignature",(?:(?!\},).)*?needle:\s*")([^"]+)(")', re.S)
db, n = pat.subn(lambda x: x.group(1) + needle + x.group(3), db, count=1)
with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)
print("applied:", n)
