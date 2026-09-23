import struct, sys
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

def off2rva(off):
    for s in secs:
        if s['raw'] <= off < s['raw'] + max(s['rsize'], s['vsize']):
            return s['va'] + (off - s['raw'])
    return 0

def rva2off(rva):
    for s in secs:
        if s['va'] <= rva < s['va'] + s['vsize']:
            return s['raw'] + (rva - s['va'])
    return None

md = Cs(CS_ARCH_X86, CS_MODE_64)
# find CALL (E8 rel32) and JMP (E9) references to given file offsets
targets = {int(a, 16): a for a in sys.argv[1:]}
start = TEXT['raw']; end = TEXT['raw'] + TEXT['vsize']
d = data
res = {t: [] for t in targets}
p = start
while p < end - 5:
    if d[p] == 0xE8 or d[p] == 0xE9:
        rel = struct.unpack_from('<i', d, p + 1)[0]
        tgt = rva2off(off2rva(p + 5) + rel)
        if tgt in targets:
            res[tgt].append(('call' if d[p] == 0xE8 else 'jmp', p))
        p += 1
    else:
        p += 1

def fn_start(xref_off, max_back=0x4000, min_cc=2):
    lo = max(TEXT['raw'], xref_off - max_back)
    cands = []
    p = xref_off - 1
    while p > lo:
        if d[p] == 0xCC:
            q = p
            while q > lo and d[q] == 0xCC:
                q -= 1
            if p - q >= min_cc:
                cands.append(p + 1)
            p = q
        else:
            p -= 1
    for s in reversed(sorted(set(cands))):
        if sweep_ok(s, xref_off):
            return s
    if min_cc > 1:
        return fn_start(xref_off, max_back, 1)
    return None

def sweep_ok(s, target):
    off = s; n = 0
    while off < target:
        got = None
        for ins in md.disasm(d[off:off + 15], off):
            if ins.address != off: continue
            got = ins; break
        if got is None: return False
        off += got.size; n += 1
        if n > 20000: return False
    return off <= target + 64 and n > 2

def frame_of(fs):
    if fs is None: return ''
    b = d[fs:fs + 48]; out = []
    for i in range(len(b) - 6):
        if b[i:i+3] == b'\x48\x81\xec':
            out.append('sub rsp,0x%X' % struct.unpack_from('<I', b, i + 3)[0])
        if b[i:i+4] == b'\x48\x8d\xac\x24':
            out.append('lea rbp,[rsp%+d]' % struct.unpack_from('<i', b, i + 4)[0])
        if b[i:i+3] == b'\x48\x83\xec':
            out.append('sub rsp,0x%X' % b[i+3])
    return ' | '.join(out[:3])

for t, a in targets.items():
    lst = res[t]
    print("=== target off 0x%X : %d call/jmp refs" % (t, len(lst)))
    for kind, p in lst[:30]:
        fs = fn_start(p)
        print("    %s@0x%X fn@%s [%s] : %s" % (kind, p, hex(fs) if fs else '?', frame_of(fs),
              d[fs:fs+32].hex(' ') if fs else '?'))
