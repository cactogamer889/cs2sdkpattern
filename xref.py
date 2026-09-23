import struct, sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

PATH = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll"
data = open(PATH, 'rb').read()
IMAGEBASE = 0x180000000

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
    vsize, va, rsize, raw = struct.unpack_from('<IIII', data, o + 8)
    chars = struct.unpack_from('<I', data, o + 36)[0]
    secs.append(dict(name=name, vsize=vsize, va=va, rsize=rsize, raw=raw, chars=chars))

TEXT = [s for s in secs if s['name'] == '.text'][0]

def off2rva(off):
    for s in secs:
        if s['raw'] <= off < s['raw'] + max(s['rsize'], s['vsize']):
            return s['va'] + (off - s['raw'])
    return None

def rva2off(rva):
    for s in secs:
        if s['va'] <= rva < s['va'] + s['vsize']:
            return s['raw'] + (rva - s['va'])
    return None

def va(off):
    r = off2rva(off)
    return None if r is None else imagebase + r

md = Cs(CS_ARCH_X86, CS_MODE_64)
md.detail = False

def findall(b, limit=50):
    res, st = [], 0
    while len(res) < limit:
        i = data.find(b, st)
        if i < 0: break
        res.append(i); st = i + 1
    return res

def code_xrefs(target_va):
    """file offsets of modrm bytes of RIP-rel instrs in .text targeting target_va"""
    out = []
    start = TEXT['raw']
    end = TEXT['raw'] + TEXT['vsize']
    p = start
    d = data
    while p < end - 5:
        b = d[p]
        if (b & 0xC7) == 0x05:
            disp = struct.unpack_from('<i', d, p + 1)[0]
            # standard: next instr = p+5
            if imagebase + off2rva(p + 5) + disp == target_va:
                out.append(('std', p))
            elif p >= start + 4 and d[p - 1] in (0xC6, 0xC7):
                # mov r/m, imm : imm32 after disp
                if imagebase + off2rva(p + 9) + disp == target_va:
                    out.append(('imm', p))
        p += 1
    return out

def data_xrefs(target_va, limit=30):
    pat = struct.pack('<Q', target_va)
    return findall(pat, limit)

def instr_start_for(p):
    """resolve instruction start s such that modrm at p and disp p+1..p+4"""
    for s in range(p, max(p - 6, 0) - 1, -1):
        for ins in md.disasm(data[s:s + 16], 0):
            if ins.address != s:
                continue
            end = s + ins.size
            # instr must end at p+5 (disp right after modrm), or p+5+4 if imm
            ok = (end == p + 5) or (end == p + 9)
            if ok and 'rip' in ins.op_str:
                return s, ins
            break
    return None, None

PROLOGUE_MNEM = {'push', 'sub', 'mov', 'endbr64', 'xor', 'pushaq', 'lea'}

def fn_start(xref_off, max_back=0x4000, min_cc=2):
    """find function start: CC-padding boundary + valid linear sweep to xref"""
    lo = max(TEXT['raw'], xref_off - max_back)
    # collect candidate boundaries: run of CC (>=min_cc) followed by plausible byte
    cands = []
    p = xref_off - 1
    while p > lo:
        if data[p] == 0xCC:
            # count run ending at p
            q = p
            while q > lo and data[q] == 0xCC:
                q -= 1
            run = p - q
            if run >= min_cc:
                s = p + 1
                cands.append(s)
            p = q
        else:
            p -= 1
    # also allow single CC or nop padding boundaries
    p = xref_off - 1
    while p > lo:
        if data[p] in (0xCC, 0x90) and (p == lo or data[p - 1] != data[p]):
            cands.append(p + 1)
        p -= 1
    cands = sorted(set(c for c in cands if c < xref_off))
    for s in reversed(cands):  # nearest first
        if sweep_ok(s, xref_off):
            return s
    # fallback: nearest cc-run even if sweep weak
    for s in reversed(cands):
        if data[s] in (0x40, 0x41, 0x44, 0x45, 0x48, 0x50, 0x51, 0x52, 0x53, 0x55, 0x56, 0x57, 0x55, 0xF3, 0x83, 0x8B, 0x8D, 0xE8):
            return s
    return None

def sweep_ok(s, target):
    off = s
    n = 0
    while off < target:
        got = None
        for ins in md.disasm(data[off:off + 15], 0):
            if ins.address != off:
                continue
            got = ins
            break
        if got is None:
            return False
        off += got.size
        n += 1
        if n > 20000:
            return False
    return off <= target + 64 and n > 2

def survey(label, needle_str, va_override=None, show_ctx=False):
    offs = findall(needle_str.encode(), 25)
    print("--- %s : %r -> %d hits" % (label, needle_str, len(offs)))
    for o in offs:
        sva = va(o)
        if sva is None:
            print("   0x%X (no va)" % o); continue
        cx = code_xrefs(sva)
        dx = data_xrefs(sva)
        line = "   str@0x%X va=0x%X code_xrefs=%d data_xrefs=%d" % (o, sva, len(cx), len(dx))
        print(line)
        for kind, p in cx[:8]:
            s, ins = instr_start_for(p)
            fs = fn_start(p) if s is not None else None
            pv = data[fs:fs + 24].hex(' ') if fs else '?'
            print("      xref kind=%s modrm@0x%X instr@%s fn@%s  prolog: %s" % (
                kind, p, hex(s) if s else '?', hex(fs) if fs else '?', pv))

if __name__ == '__main__':
    import io
    targets = sys.argv[1:]
    for t in targets:
        survey(t, t)
