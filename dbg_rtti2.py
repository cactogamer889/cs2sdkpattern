import struct

PATH = r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll'
data = open(PATH, 'rb').read()
e_lfanew = struct.unpack_from('<I', data, 0x3C)[0]
opt_off = e_lfanew + 4 + 20
imagebase = struct.unpack_from('<Q', data, opt_off + 24)[0]
nsec = struct.unpack_from('<H', data, e_lfanew + 6)[0]
size_opt = struct.unpack_from('<H', data, e_lfanew + 20)[0]
sec_off = opt_off + size_opt
secs = []
for i in range(nsec):
    o = sec_off + i * 40
    name = data[o:o+8].rstrip(b'\x00').decode('ascii','replace')
    vsz, va, rsz, raw = struct.unpack_from('<IIII', data, o + 8)
    secs.append({'name': name, 'va': va, 'vsz': vsz, 'raw': raw, 'rsz': rsz})

# find .?AV name in .data
data_sec = [s for s in secs if s['name'] == '.data'][0]
blob = data[data_sec['raw']:data_sec['raw'] + data_sec['rsz']]
i = blob.find(b'.?AV')
end = blob.find(b'\x00', i)
cls_raw = blob[i:end].decode('ascii', 'replace')
name_rva = data_sec['va'] + i
td_rva = name_rva - 16
print('class:', cls_raw, 'name_rva:', hex(name_rva), 'td_rva:', hex(td_rva))
# bytes 16 before name (TypeDescriptor?)
pre = blob[i-16:i]
print('TD guess (16B before name):', pre.hex())

# search u32 td_rva in .data and .rdata
needle = struct.pack('<I', td_rva)
for s in secs:
    if s['name'] not in ('.data', '.rdata'):
        continue
    b2 = data[s['raw']:s['raw'] + s['rsz']]
    p, hits = 0, []
    while True:
        j = b2.find(needle, p)
        if j < 0: break
        hits.append(j); p = j + 1
        if len(hits) > 6: break
    print(s['name'], 'td_rva hits:', [hex(s['va'] + h) for h in hits])
    for h in hits[:4]:
        colpos = h - 8
        if colpos >= 0 and colpos + 16 <= len(b2):
            off_v, cd, td, self_v = struct.unpack_from('<IIII', b2, colpos)
            col_rva = s['va'] + colpos
            print(f'  col@{hex(colpos)}: off={hex(off_v)} cd={hex(cd)} td={hex(td)} self={hex(self_v)} col_rva={hex(col_rva)} selfmatch={self_v == col_rva}')

# Also: maybe TD layout different: check what's at name_rva-16 as u64s
print('u64[-2]:', hex(struct.unpack_from('<Q', blob, i-16)[0]), 'u64[-1]:', hex(struct.unpack_from('<Q', blob, i-8)[0]))
# and search for ptr-to-name (some layouts: TD contains ptr not inline) 
needle_nameptr = struct.pack('<Q', imagebase + name_rva)
for s in secs:
    if s['name'] not in ('.data', '.rdata'):
        continue
    b2 = data[s['raw']:s['raw'] + s['rsz']]
    p, hits = 0, []
    while True:
        j = b2.find(needle_nameptr, p)
        if j < 0: break
        hits.append(j); p = j + 1
        if len(hits) > 4: break
    print(s['name'], 'nameptr hits:', [hex(s['va'] + h) for h in hits])
