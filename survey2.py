import struct, sys, os, json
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

def findall(b, limit=60):
    res, st = [], 0
    while len(res) < limit:
        i = data.find(b, st)
        if i < 0: break
        res.append(i); st = i + 1
    return res

def full_str_start(off):
    s = off
    while s > 0 and data[s - 1] != 0:
        s -= 1
        if off - s > 4096: break
    return s

def full_str(s):
    e = data.find(b'\0', s)
    return data[s:e if e > s else s + 80]

md = Cs(CS_ARCH_X86, CS_MODE_64)
CTX = os.environ.get('CTX') == '1'

# targets: label -> set of VAs (expanded full-string starts)
STRINGS = sys.argv[1:]
targets = {}
label_va = {}
for s in STRINGS:
    for o in findall(s.encode()):
        fs = full_str_start(o)
        va_ = imagebase + off2rva(fs)
        targets.setdefault(va_, []).append((s, o, fs))
        label_va.setdefault(s, []).append((o, fs, va_))

print("targets: %d full-string VAs" % len(targets))
hits = {v: [] for v in targets}

start = TEXT['raw']; end = TEXT['raw'] + TEXT['vsize']
p = start; d = data; ib = imagebase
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

def instr_start_for(p):
    best = None
    for s in range(max(p - 6, 0), p + 1):
        for ins in md.disasm(data[s:s + 16], s):
            if ins.address != s: continue
            endi = s + ins.size
            if endi in (p + 5, p + 9) and 'rip' in ins.op_str:
                if best is None or ins.size > best[1].size:
                    best = (s, ins)
            break
    return best[0] if best else None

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

def frame_of(fs):
    if fs is None: return ''
    b = data[fs:fs + 40]; out = []
    for i in range(len(b) - 6):
        if b[i:i+3] == b'\x48\x81\xec':
            out.append('sub rsp,0x%X' % struct.unpack_from('<I', b, i + 3)[0])
        if b[i:i+4] == b'\x48\x8d\xac\x24':
            out.append('lea rbp,[rsp%+d]' % struct.unpack_from('<i', b, i + 4)[0])
        if b[i:i+3] == b'\x48\x83\xec':
            out.append('sub rsp,0x%X' % b[i+3])
    return ' | '.join(out[:3])

def ctx_dump(modrm_off, before=3, after=8):
    s, _ = instr_start_for(modrm_off), None
    if s is None: return []
    off = s - 0 if False else s
    lines = []
    # rewind 3 instrs
    stack = []
    o = s
    for _ in range(before):
        prev = None
        for cand in range(max(o - 8, 0), o):
            ins = None
            for i2 in md.disasm(data[cand:cand + 15], cand):
                if i2.address != cand: continue
                ins = i2; break
            if ins and ins.address + ins.size == o:
                prev = ins; break
        if prev is None: break
        stack.append(prev); o = prev.address
    seq = list(reversed(stack))
    o = s
    for _ in range(after + 1):
        ins = None
        for i2 in md.disasm(data[o:o + 15], o):
            if i2.address != o: continue
            ins = i2; break
        if ins is None: break
        seq.append(ins); o += ins.size
    for ins in seq:
        lines.append("      0x%X: %s %s" % (ins.address, ins.mnemonic, ins.op_str))
    return lines

for s in STRINGS:
    print("### needle-string %r : %d hits" % (s, len(label_va.get(s, []))))

for va_, lst in sorted(targets.items(), key=lambda x: x[0]):
    for (s, o, fs_) in lst[:3]:
        ftxt = ''
        if fs_ != o:
            ftxt = ' fullstr@0x%X "%s"' % (fs_, full_str(fs_)[:70].decode('latin1', 'replace'))
        print("=== %r hit@0x%X va=0x%X code_xrefs=%d%s" % (s, o, va_, len(lst) if False else len(hits[va_]), ftxt))
    for kind, p in hits[va_][:40]:
        ins_off = instr_start_for(p)
        fs = fn_start(p) if ins_off is not None else None
        pv = data[fs:fs + 32].hex(' ') if fs else '?'
        print("    modrm@0x%X instr@%s fn@%s [%s] : %s" % (p, hex(ins_off) if ins_off else '?', hex(fs) if fs else '?', frame_of(fs), pv))
        if CTX:
            for ln in ctx_dump(p):
                print(ln)
