import re
with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()
# trace_bullet_update: bytes exist only in server.dll (TraceBullet fn rva 0x262070)
pat = re.compile(r'(name:\s*"trace_bullet_update",(?:(?!\},).)*?module:\s*")client\.dll(")')
db, n = pat.subn(lambda x: x.group(1) + "server.dll" + x.group(2), db, count=1)
print("module->server:", n)
pat2 = re.compile(r'(name:\s*"trace_bullet_update",(?:(?!\},).)*?needle:\s*")([^"]+)(")', re.S)
nd = "50 48 8B CF 48 89 5C 24 20 E8 ? ? ? ? F3 41 0F 10 56 FC 48 8D 4D D0 48 8B 7D 80 48 8B D6 0F 5A D2 E8 ? ? ? ? 41 B9 01 00 00 00"
db, n2 = pat2.subn(lambda x: x.group(1) + nd + x.group(3), db, count=1)
print("needle:", n2)
with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)
