import re, os

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

# DrawCrosshair actual needle(s)
for m in re.finditer(r'name:\s*"([^"]*[Cc]rosshair[^"]*)"\s*,\s*module:\s*"([^"]+)"\s*,\s*needle:\s*"([^"]+)"', db, re.I):
    print('DB:', m.group(1), '|', m.group(2), '|', m.group(3)[:90])

# sanity: count prefix in new client
CLIENT = r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll'
data = open(CLIENT, 'rb').read()
print('prefix 48895C24 count:', data.count(bytes.fromhex('48895C24')))
print('E8 count:', data.count(b'\xE8'))
# find DrawCrosshair-style: 48 89 5C 24 ? 57 48 83 EC ? 48 8B D9 E8
rx = re.compile(b'\x48\x89\x5C\x24.\x57\x48\x83\xEC.\x48\x8B\xD9\xE8')
hits = rx.findall(data)
print('DrawCrosshair-ish:', len(hits), [hex(m.start()) for m in rx.finditer(data)][:5])
