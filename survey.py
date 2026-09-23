import struct, sys, json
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

def findall(b, limit=60):
    res, st = [], 0
    while len(res) < limit:
        i = data.find(b, st)
        if i < 0: break
        res.append(i); st = i + 1
    return res

def ctx(off, before=30, after=70):
    s = max(0, off - before)
    return ''.join(chr(c) if 32 <= c < 127 else '.' for c in data[s:off + after])

md = Cs(CS_ARCH_X86, CS_MODE_64)

# ---- target list: (label, string_bytes) ----
STRINGS = sys.argv[1:]
LABELS = []
for s in STRINGS:
    for o in findall(s.encode()):
        LABELS.append((s, o, imagebase + off2rva(o)))

targets = {}
for s, o, sva in LABELS:
    targets.setdefault(sva, []).append((s, o))

print("targets: %d string VAs" % len(targets))
hits = {sva: [] for sva in targets}

# single scan over .text
start = TEXT['raw']; end = TEXT['raw'] + TEXT['vsize']
p = start
d = data
ib = imagebase
while p < end - 9:
    if (d[p] & 0xC7) == 0x05:
        disp = struct.unpack_from('<i', d, p + 1)[0]
        nxt = ib + off2rva(p + 5)
        t = nxt + disp
        if t in hits:
            hits[t].append(('std', p))
        elif d[p - 1] in (0xC6, 0xC7):
            t2 = ib + off2rva(p + 9) + disp
            if t2 in hits:
                hits[t2].append(('imm', p))
    p += 1

def instr_start_for(p):
    for s in range(p, max(p - 6, 0) - 1, -1):
        for ins in md.disasm(data[s:s + 16], s):
            if ins.address != s:
                continue
            endi = s + ins.size
            if endi in (p + 5, p + 9) and 'rip' in ins.op_str:
                return s
            break
    return None

def fn_start(xref_off, max_back=0x3000):
    lo = max(TEXT['raw'], xref_off - max_back)
    cands = []
    p = xref_off - 1
    while p > lo:
        if data[p] == 0xCC:
            q = p
            while q > lo and data[q] == 0xCC:
                q -= 1
            if p - q >= 2:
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

def frame_of(fs):
    if fs is None: return ''
    b = data[fs:fs + 40]
    out = []
    for i in range(len(b) - 6):
        if b[i:i+3] == b'\x48\x81\xec':
            out.append('sub rsp,0x%X' % struct.unpack_from('<I', b, i + 3)[0])
        if b[i:i+3] == b'\x48\x8d\xac\x24'[:3] and b[i:i+4] == b'\x48\x8d\xac\x24':
            out.append('lea rbp,[rsp-0x%X]' % struct.unpack_from('<i', b, i + 4)[0])
        if b[i:i+3] == b'\x48\x83\xec':
            out.append('sub rsp,0x%X' % b[i+3])
    return ' | '.join(out[:3])

for sva, lst in sorted(hits.items(), key=lambda x: x[0]):
    for s, o in targets[sva]:
        print("=== %r str@0x%X va=0x%X code_xrefs=%d data_xrefs=%d" % (s, o, sva, len(lst), len(findall(struct.pack('<Q', sva), 40))))
    for kind, p in lst[:60]:
        ins_off = instr_start_for(p)
        fs = fn_start(p) if ins_off is not None else None
        pv = data[fs:fs + 32].hex(' ') if fs else '?'
        print("    modrm@0x%X instr@%s fn@%s [%s] : %s" % (p, hex(ins_off) if ins_off else '?', hex(fs) if fs else '?', frame_of(fs), pv))
