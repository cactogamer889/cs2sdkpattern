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

def findall(b, limit=40):
    res, st = [], 0
    while len(res) < limit:
        i = data.find(b, st)
        if i < 0: break
        res.append(i); st = i + 1
    return res

md = Cs(CS_ARCH_X86, CS_MODE_64)

def instr_start_for(p):
    for s in range(p, max(p - 6, 0) - 1, -1):
        for ins in md.disasm(data[s:s + 16], s):
            if ins.address != s: continue
            if s + ins.size in (p + 5, p + 9) and 'rip' in ins.op_str:
                return s
            break
    return None

def fn_start(xref_off, max_back=0x4000):
    lo = max(TEXT['raw'], xref_off - max_back)
    cands = []
    p = xref_off - 1
    while p > lo:
        if data[p] == 0xCC:
            q = p
            while q > lo and data[q] == 0xCC:
                q -= 1
            cands.append(p + 1)
            p = q
        else:
            p -= 1
    for s in reversed(sorted(set(cands))):
        if sweep_ok(s, xref_off):
            return s
    return None

def sweep_ok(s, target):
    off = s; n = 0
    while off < target:
        got = None
        for ins in md.disasm(data[off:off + 15], off):
            if ins.address != off: continue
            got = ins; break
        if got is None: return False
        off += got.size; n += 1
        if n > 20000: return False
    return off <= target + 64 and n > 2

targets = {}
for a in sys.argv[1:]:
    targets[int(a, 16)] = a

hits = {v: [] for v in targets}
p = TEXT['raw']; end = TEXT['raw'] + TEXT['vsize']; d = data; ib = imagebase
while p < end - 9:
    if (d[p] & 0xC7) == 0x05:
        disp = struct.unpack_from('<i', d, p + 1)[0]
        t = ib + off2rva(p + 5) + disp
        if t in hits:
            hits[t].append(('std', p))
        elif d[p - 1] in (0xC6, 0xC7):
            t2 = ib + off2rva(p + 9) + disp
            if t2 in hits:
                hits[t2].append(('imm', p))
    p += 1

for t, lst in hits.items():
    dx = [hex(o) for o in findall(struct.pack('<Q', t), 20)]
    print("=== VA 0x%X (%s) : code_xrefs=%d data_ptr@%s" % (t, targets[t], len(lst), dx))
    for kind, p in lst[:20]:
        ins = instr_start_for(p)
        fs = fn_start(p) if ins is not None else None
        print("    modrm@0x%X instr@%s fn@%s : %s" % (p, hex(ins) if ins else '?', hex(fs) if fs else '?',
              data[fs:fs+32].hex(' ') if fs else '?'))
