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
    ch = struct.unpack_from('<I', data, o + 36)[0]
    secs.append((name, va, vsz, raw, rsz, ch))
    print(name, hex(va), hex(vsz), hex(raw), hex(rsz))

rdata = [s for s in secs if s[0] == '.rdata']
print('rdata found:', bool(rdata))
rd = rdata[0]
blob = data[rd[3]:rd[3]+rd[4]]
cnt = 0
pos = 0
first = []
while True:
    i = blob.find(b'.?AV', pos)
    if i < 0: break
    cnt += 1
    if len(first) < 5:
        end = blob.find(b'\x00', i)
        first.append(blob[i:end])
    pos = i + 1
print('.?AV count in .rdata:', cnt, first)

# sample: pick a known name e.g. CBaseUserCmdPB
name_va = None
pos = 0
while True:
    i = blob.find(b'.?AVCBaseUserCmdPB', pos)
    if i < 0: break
    name_va = rd[1] + i
    print('found CBaseUserCmdPB at rva', hex(name_va))
    break
if name_va:
    td_rva = (name_va - imagebase) - 16
    print('td_rva:', hex(td_rva))
    needle = struct.pack('<I', td_rva)
    hits = []
    p = 0
    while True:
        j = blob.find(needle, p)
        if j < 0: break
        hits.append(j)
        p = j + 1
        if len(hits) > 10: break
    print('u32 hits for td_rva:', [hex(rd[1]+h) for h in hits])
    for h in hits:
        if h % 4 == 0 and h >= 8:
            self_rva = struct.unpack_from('<I', blob, h + 4)[0]  # wait COL: pType at +8, self at +12 relative to COL start; h is position of td field => col=h-8
        colpos = h - 8
        if colpos >= 0 and colpos % 4 == 0:
            self_rva = struct.unpack_from('<I', blob, colpos + 12)[0]
            col_rva = rd[1] + colpos
            print(f'  cand col@{hex(colpos)} self={hex(self_rva)} col_rva={hex(col_rva)} match={self_rva == col_rva}')
