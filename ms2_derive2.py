import struct, re

PATH = r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64\materialsystem2.dll'
data = open(PATH, 'rb').read()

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

def off_to_rva(off):
    for name, va, vsz, raw, rsz in sections:
        if raw <= off < raw + rsz:
            return va + (off - raw)
    return None

def rva_to_off(rva):
    for name, va, vsz, raw, rsz in sections:
        if va <= rva < va + max(vsz, rsz):
            return raw + (rva - va)
    return None

text = [s for s in sections if s[0].startswith(b'.text')][0]
text_bytes = data[text[3]:text[3] + text[4]]
text_rva = text[1]

def find_str(s):
    b = s.encode()
    out, start = [], 0
    while True:
        i = data.find(b, start)
        if i < 0: break
        out.append(off_to_rva(i)); start = i + 1
    return out

def xrefs_to(va):
    hits = []
    # generic: [REX] opcode(8D/8B) modrm&0xC7==0x05 -> disp32 after
    n = len(text_bytes)
    i = 0
    while i < n - 7:
        b = text_bytes[i]
        rex = 0
        op_i = i
        if 0x40 <= b <= 0x4F:
            rex = 1; op_i = i + 1
        op = text_bytes[op_i]
        if op in (0x8D, 0x8B, 0x89) and op_i + 1 < n:
            modrm = text_bytes[op_i + 1]
            if (modrm & 0xC7) == 0x05:
                disp_off = op_i + 2
                disp = struct.unpack_from('<i', text_bytes, disp_off)[0]
                inst_rva = text_rva + i
                end = text_rva + disp_off + 4
                if end + disp == va:
                    hits.append(inst_rva)
        # abs64: 48/49 B8-BF imm64 = va
        if b in (0x48, 0x49) and op_i < n and 0xB8 <= text_bytes[op_i] <= 0xBF and op_i + 9 <= n:
            imm = struct.unpack_from('<Q', text_bytes, op_i + 1)[0]
            if imm == va:
                hits.append(text_rva + i)
        i += 1
    return hits

def fn_entry(xref_rva):
    off = rva_to_off(xref_rva)
    limit = max(text[3], off - 0x8000)
    i = off
    run = 0
    while i > limit:
        if data[i] == 0xCC:
            run += 1
            if run >= 2:
                j = i
                while data[j] == 0xCC and j < off: j += 1
                if j <= off:
                    return off_to_rva(j)
        else:
            run = 0
        i -= 1
    return None

def mask_40(fn_rva):
    off = rva_to_off(fn_rva)
    raw = data[off:off+48]
    toks, i = [], 0
    while i < len(raw):
        b = raw[i]
        # REX?
        rex_i = i
        if 0x40 <= b <= 0x4F and i + 1 < len(raw) and raw[i+1] in (0x8D, 0x8B, 0xB8, 0xB9, 0xBA, 0xBB, 0xBF, 0xC7, 0x81, 0x83, 0x80):
            toks.append('%02X' % b); i += 1; b = raw[i]
        if b in (0xE8, 0xE9) and i + 5 <= len(raw):
            toks.append('%02X' % b); toks += ['??']*4; i += 5; continue
        if b in (0x8D, 0x8B) and i + 6 <= len(raw) and (raw[i+1] & 0xC7) == 0x05:
            toks.append('%02X' % b); toks.append('%02X' % raw[i+1]); toks += ['??']*4; i += 6; continue
        if b in (0xC7,) and i + 6 <= len(raw) and (raw[i+1] & 0xC0) == 0x80:  # mov r/m32,imm32 w/ disp32
            toks.append('C7'); toks.append('%02X' % raw[i+1]); toks += ['??']*4 + ['??']*4; i += 10; continue
        if b == 0x81 and i + 6 <= len(raw) and (raw[i+1] & 0xC7) == 0x05:
            toks.append('81'); toks.append('%02X' % raw[i+1]); toks += ['??']*4 + ['??']*4; i += 10; continue
        if b == 0x68 and i + 5 <= len(raw):
            toks.append('68'); toks += ['??']*4; i += 5; continue
        if b in (0xB8,0xB9,0xBA,0xBB,0xBF,0xBD,0xBE) and i + 5 <= len(raw):
            toks.append('%02X' % b); toks += ['??']*4; i += 5; continue
        if b in (0x80,0x83) and i + 3 <= len(raw):
            toks.append('%02X' % b); toks.append('%02X' % raw[i+1]); toks.append('??'); i += 3; continue
        if b == 0x83 and i + 3 <= len(raw):
            toks.append('83'); toks.append('%02X' % raw[i+1]); toks.append('??'); i += 3; continue
        toks.append('%02X' % b); i += 1
    return toks

def file_scan(needle):
    parts = []
    for t in needle.split():
        if t in ('?', '??'):
            parts.append(b'.')
        else:
            parts.append(re.escape(bytes([int(t, 16)])))
    rx = re.compile(b''.join(parts))
    return [m.start() for m in rx.finditer(data)]

def derive(name, anchors):
    print(f"\n== {name}")
    fn = None
    for a in anchors:
        for sva in find_str(a)[:6]:
            xr = xrefs_to(sva)
            print(f"  '{a}' @rva {hex(sva)} xrefs={[hex(x) for x in xr][:6]}")
            for x in xr:
                fe = fn_entry(x)
                if fe:
                    fn = fe
                    print(f"    -> fn {hex(fe)}")
                    break
            if fn: break
        if fn: break
    if not fn:
        print("  NO FN"); return
    toks = mask_40(fn)
    for L in range(20, len(toks) + 1, 4):
        cand = ' '.join(toks[:L])
        hits = file_scan(cand)
        if len(hits) == 1 and hits[0] == rva_to_off(fn):
            print(f"  OK n=1 L={L}")
            print(f"  NEEDLE: {cand}")
            return
        if len(hits) > 6: 
            continue
    # final attempt full
    cand = ' '.join(toks)
    hits = file_scan(cand)
    print(f"  final n={len(hits)} off-target={[hex(off_to_rva(h)) for h in hits][:3]}")
    if len(hits) == 1:
        print(f"  NEEDLE: {cand}")

derive("CMaterial2_LoadShadersAndSetupModes", ["LoadShadersAndSetupModes"])
derive("CVfxProgramData_FindOrCreateStaticComboData_CacheGate", ["FindOrCreateStaticComboDataInCache", "StaticComboDataInCache"])
# redo GetVertex to print final needle too
derive("CMaterial2_GetVertexShaderInputSignature", ["CMaterial2::GetVertexShaderInputSignature"])
