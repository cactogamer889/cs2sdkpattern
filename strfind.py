import struct, sys, re
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

PATH = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll"
data = open(PATH, 'rb').read()
e_lfanew = struct.unpack_from('<I', data, 0x3C)[0]
nsec = struct.unpack_from('<H', data, e_lfanew + 6)[0]
optsz = struct.unpack_from('<H', data, e_lfanew + 20)[0]
opt_off = e_lfanew + 24
imagebase = struct.unpack_from('<Q', data, opt_off + 24)[0]
sect_off = opt_off + optsz
secs = []
for i in range(nsec):
    o = sect_off + i * 40
    name = data[o:o+8].rstrip(b'\0').decode('latin1')
    vsize, va_, rsize, raw = struct.unpack_from('<IIII', data, o + 8)
    chars = struct.unpack_from('<I', data, o + 36)[0]
    secs.append(dict(name=name, vsize=vsize, va=va_, rsize=rsize, raw=raw, chars=chars))
TEXT = [s for s in secs if s['name'] == '.text'][0]
DATA_SECS = [s for s in secs if s['name'] in ('.rdata', '.data')]

def off2rva(off):
    for s in secs:
        if s['raw'] <= off < s['raw'] + max(s['rsize'], s['vsize']):
            return s['va'] + (off - s['raw'])
    return 0

# collect C strings from .rdata and .data
strings = []
for s in DATA_SECS:
    start = s['raw']; end = s['raw'] + s['rsize']
    i = start
    d = data
    while i < end:
        if 32 <= d[i] < 127:
            j = i
            while j < end and 32 <= d[j] < 127:
                j += 1
            if j - i >= 4 and (j >= end or d[j] == 0):
                strings.append((i, d[i:j].decode('latin1')))
            i = j + 1
        else:
            i += 1

rx = re.compile(sys.argv[1], re.I)
pat = rx.pattern
hits = [(o, s) for o, s in strings if rx.search(s)]
print("strings matching /%s/: %d" % (pat, len(hits)))
for o, s in hits[:60]:
    print("  0x%X: %s" % (o, s[:110]))
