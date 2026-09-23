import re
with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()
needle = "55 53 41 56 48 8B EC 48 83 EC 70 65 48 8B 04 25 58 00 00 00 8B 0D ? ? ? ? 41 BE 68 00 00 00 48 8B 1C C8 42 8B 04 33 39 05 01 68 02 02 0F 8F 43 07 00 00"
pat = re.compile(r'(name:\s*"CalcViewmodel",\s*\n\s*(?:module:\s*"[^"]+",\s*\n\s*)?needle:\s*")([^"]+)(")')
if pat.search(db):
    db = pat.sub(lambda m: m.group(1) + needle + m.group(3), db, count=1)
    with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
        f.write(db)
    print("CalcViewmodel updated (multiline)")
else:
    # try inline wider
    pat2 = re.compile(r'(name:\s*"CalcViewmodel"[^\n]*\n[^\n]*needle:\s*")([^"]+)(")')
    if pat2.search(db):
        db = pat2.sub(lambda m: m.group(1) + needle + m.group(3), db, count=1)
        with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
            f.write(db)
        print("CalcViewmodel updated (2-line)")
    else:
        print("STILL NOT FOUND")
