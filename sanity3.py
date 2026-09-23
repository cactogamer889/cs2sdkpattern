data = open(r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll', 'rb').read()
p1 = bytes.fromhex('48 8B 47 38')
p2 = bytes.fromhex('48 8B C4 4C 89 40 18 48 89 50 10 48 89 48 08')
print('prediction prefix (48 8B 47 38):', data.count(p1))
print('drawcrosshair prefix:', data.count(p2))
# maybe file has null bytes mapping issue? count total size + search via find
i = data.find(p2)
print('first drawcross prefix at:', hex(i) if i >= 0 else 'NOT FOUND')
i = data.find(p1)
print('first prediction prefix at:', hex(i) if i >= 0 else 'NOT FOUND')
# full prediction needle manual: 48 8B 47 38 48 8D 0D ?? ?? ?? ?? 48 89 05
import re
rx = re.compile(b'\x48\x8B\x47\x38\x48\x8D\x0D....\x48\x89\x05')
print('pred+lea+mov:', len(rx.findall(data)))
rx2 = re.compile(b'\x48\x8B\xC4\x4C\x89\x40.\x48\x89\x50\x10\x48\x89\x48\x08')
print('drawcross full-prefix wildcard byte:', len(rx2.findall(data)))
