import struct, re

PATH = r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64\materialsystem2.dll'
data = open(PATH, 'rb').read()

# --- PE parse ---
e_lfanew = struct.unpack_from('<I', data, 0x3C)[0]
opt_off = e_lfanew + 4 + 20
imagebase = struct.unpack_from('<Q', data, opt_off + 24)[0]
nsec = struct.unpack_from('<H', data, e_lfanew + 6)[0]
size_opt = struct.unpack_from('<H', data, e_lfanew + 20)[0]
sec_off = opt_off + size_opt
sections = []
for i in range(nsec):
    o = sec_off + i * 40
    name = data[o:o+8].rstrip(b'\x00')
    vsz, va, rsz, raw = struct.unpack_from('<IIII', data, o + 8)
    sections.append((name, va, vsz, raw, rsz))
print('imagebase', hex(imagebase))
for s in sections:
    print(' ', s[0], 'va', hex(s[1]), 'raw', hex(s[3]))

def rva_to_off(rva):
    for name, va, vsz, raw, rsz in sections:
        if va <= rva < va + max(vsz, rsz):
            return raw + (rva - va)
    return None

def off_to_rva(off):
    for name, va, vsz, raw, rsz in sections:
        if raw <= off < raw + rsz:
            return va + (off - raw)
    return None

text = [s for s in sections if s[0].startswith(b'.text')][0]
rdata = [s for s in sections if s[0].startswith(b'.rdata')][0]

def find_str(s):
    b = s.encode()
    res = []
    start = 0
    while True:
        i = data.find(b, start)
        if i < 0: break
        rva = off_to_rva(i)
        res.append((i, rva))
        start = i + 1
    return res

# --- string xrefs: scan .text for RIP-rel pointing at va ---
text_raw, text_rva, text_rsz = text[3], text[1], text[4]
text_bytes = data[text_raw:text_raw + text_rsz]

RIP_PREFIX = [
    (b'\x48\x8D\x05', 3), (b'\x48\x8D\x0D', 3), (b'\x48\x8D\x15', 3),
    (b'\x4C\x8D\x05', 3), (b'\x4C\x8D\x0D', 3), (b'\x4C\x8D\x15', 3),
    (b'\x48\x8B\x05', 3), (b'\x48\x8B\x0D', 3), (b'\x48\x8B\x15', 3),
    (b'\x48\x8B\x1D', 3), (b'\x48\x8B\x35', 3), (b'\x48\x8B\x3D', 3),
    (b'\x4C\x8B\x05', 3), (b'\x4C\x8B\x0D', 3), (b'\x4C\x8B\x15', 3),
    (b'\x4C\x8B\x1D', 3), (b'\x4C\x8B\x25', 3), (b'\x4C\x8B\x2D', 3),
    (b'\x4C\x8B\x35', 3), (b'\x4C\x8B\x3D', 3),
]

def xrefs_to(va):
    hits = []
    for pref, disp_at in RIP_PREFIX:
        start = 0
        while True:
            i = text_bytes.find(pref, start)
            if i < 0: break
            disp = struct.unpack_from('<i', text_bytes, i + disp_at)[0]
            inst_rva = text_rva + i
            target = inst_rva + disp_at + 4 + disp
            if target == va:
                hits.append(inst_rva)
            start = i + 1
    return hits

def fn_entry(xref_rva):
    # walk back to CC padding then first non-CC (allow up to 0x4000)
    off = rva_to_off(xref_rva)
    start = off
    limit = max(text_raw, off - 0x6000)
    i = off
    while i > limit:
        if data[i] == 0xCC:
            # found padding; scan forward to non-CC
            j = i
            while j < off and data[j] == 0xCC:
                j += 1
            if j <= off:
                # boundary: fn starts at j if previous were CC
                return off_to_rva(j)
        i -= 1
    return None

def build_mask40(fn_rva):
    off = rva_to_off(fn_rva)
    raw = data[off:off+40]
    toks = []
    i = 0
    while i < len(raw):
        b = raw[i]
        # E8/E9 rel32
        if b in (0xE8, 0xE9) and i + 4 < len(raw):
            toks.append('%02X' % b); toks += ['??'] * 4; i += 5; continue
        # RIP-rel: modrm mod00 rm101 after opcode (various 2/3-byte)
        handled = False
        for pref, disp_at in RIP_PREFIX:
            if raw[i:i+len(pref)] == pref and i + disp_at + 4 <= len(raw):
                toks += ['%02X' % x for x in pref]
                toks += ['??'] * 4
                i += disp_at + 4; handled = True; break
        if handled: continue
        # mask common immediates
        if b in (0x68,) and i + 4 < len(raw):  # push imm32
            toks.append('68'); toks += ['??'] * 4; i += 5; continue
        if b in (0x6A,) and i + 1 < len(raw):   # push imm8
            toks.append('6A'); toks.append('??'); i += 2; continue
        if b in (0xB8,0xB9,0xBA,0xBB,0xBF,0xBD,0xBE) and i + 4 < len(raw):
            toks.append('%02X' % b); toks += ['??'] * 4; i += 5; continue
        if b == 0xC7 and i + 5 < len(raw):      # mov r/m,imm32 (assume modrm + disp0)
            # conservative: mask only if modrm suggests no disp: skip masking mod with disp
            toks.append('C7'); i += 1; continue
        if b in (0x81,) and i + 6 <= len(raw):
            toks.append('81'); toks += ['??'] * 4; i += 5; continue  # rough
        if b in (0x80,0x83) and i + 2 < len(raw):
            toks.append('%02X' % b); toks.append('??'); toks.append('%02X' % raw[i+2]); i += 3; continue
        toks.append('%02X' % b); i += 1
    return ' '.join(toks[:60])

def file_scan(needle):
    parts = []
    for t in needle.split():
        if t in ('?', '??'):
            parts.append(b'.')
        else:
            parts.append(re.escape(bytes([int(t, 16)])))
    rx = re.compile(b''.join(parts))
    return [m.start() for m in rx.finditer(data)]

targets = [
    ("CMaterial2_GetVertexShaderInputSignature", ["CMaterial2::GetVertexShaderInputSignature", "GetVertexShaderInputSignature"]),
    ("CMaterial2_LoadShadersAndSetupModes", ["LoadShadersAndSetupModes"]),
    ("CVfxProgramData_FindOrCreateStaticComboData_CacheGate", ["FindOrCreateStaticComboDataInCache", "StaticComboData", "CacheGate"]),
]

for name, anchors in targets:
    print(f"\n== {name}")
    found_fn = None
    for a in anchors:
        strs = find_str(a)
        print(f"  anchor '{a}': {[(hex(r)) for _, r in strs][:5]}")
        for _, sva in strs:
            xr = xrefs_to(sva)
            print(f"    xrefs: {[hex(x) for x in xr][:8]}")
            for x in xr[:6]:
                fe = fn_entry(x)
                if fe:
                    print(f"      xref {hex(x)} -> fn {hex(fe)}")
                    found_fn = fe
                    break
            if found_fn: break
        if found_fn: break
    if not found_fn:
        print("  NO FN"); continue
    for L in (40, 32, 24, 48, 56):
        needle = build_mask40(found_fn)
        # rebuild at length L: truncate
        toks = needle.split()[:L]
        # extend literal if truncated mid
        cand = ' '.join(toks)
        hits = file_scan(cand)
        if len(hits) == 1 and hits[0] == rva_to_off(found_fn):
            print(f"  OK n=1 fn={hex(found_fn)} L={L}")
            print(f"  NEEDLE: {cand}")
            break
        elif len(hits) == 1:
            print(f"  n=1 but off-target {hex(off_to_rva(hits[0]))} L={L}")
        else:
            print(f"  n={len(hits)} L={L}")
