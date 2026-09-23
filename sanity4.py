import re
data = open(r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll', 'rb').read()
rx = re.compile(b'\x48\x8B\x47\x38\x48\x8D\x0D....\x48\x89\x05')
m = rx.search(data)
print('match at', hex(m.start()))
tail = data[m.start():m.start()+45]
print('bytes:', ' '.join(f'{b:02X}' for b in tail))
# desired tail after 48 89 05 ???? : 48 8D 15 ???? 83 FD 03
want = re.compile(b'\x48\x8B\x47\x38\x48\x8D\x0D....\x48\x89\x05....\x48\x8D\x15....\x83\xFD\x03')
print('full match:', len(want.findall(data)))
