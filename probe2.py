#!/usr/bin/env python3
import struct, re, bisect, sys
import derive_needles as dn

M = {k: dn.load(p) for k, p in dn.MODS.items()}

def all_targets(m):
    out = []
    d = m['data']
    for s in m['secs']:
        if not s['exec']: continue
        seg = d[s['rawptr']:s['rawptr'] + s['rawsz']]
        base_va = m['base'] + s['va']
        for mt in dn.RIPRX.finditer(seg):
            p = mt.start()
            if 0x40 <= seg[p] <= 0x4F:
                if p + 7 > len(seg) or (seg[p + 2] & 0xC7) != 0x05: continue
                ilen, disp = 7, struct.unpack_from('<i', seg, p + 3)[0]
            else:
                if p + 6 > len(seg) or (seg[p + 1] & 0xC7) != 0x05: continue
                ilen, disp = 6, struct.unpack_from('<i', seg, p + 2)[0]
            out.append((base_va + p + ilen + disp, s['rawptr'] + p))
    out.sort()
    return out

print('targets...', flush=True)
T = {k: all_targets(m) for k, m in M.items()}
for k in T: print(k, len(T[k]), flush=True)

def xrefs_exact(mod, va):
    ts = T[mod]
    i = bisect.bisect_left(ts, (va,))
    out = []
    while i < len(ts) and ts[i][0] == va:
        out.append(ts[i][1]); i += 1
    return out

def lit_start_off(m, occ_off):
    return m['data'].rfind(b'\x00', 0, occ_off) + 1

def derive_from_xrefs(m, inst_offs, tag, maxlen=6):
    seen = set()
    for x in inst_offs[:maxlen]:
        for cand in dn.candidates(m, x):
            if cand in seen: continue
            if not dn.valid_start(m, cand, x): continue
            seen.add(cand)
            for L in dn.LENGTHS:
                nd = dn.build_needle(m, cand, L)
                if not nd: continue
                n, off = dn.rx_count(m, nd)
                rva = dn.off2va(m, off)[0] - m['base'] if off is not None else None
                print(f'      [{tag}] fn={hex(cand)} L={L} n={n} off={hex(off) if off is not None else None} rva={hex(rva) if rva else None}', flush=True)
                if n == 1:
                    return dict(needle=nd, matches=1, status='ok', off=off)
            break
    return None

def show_lit(mod, occ_va, tag=''):
    m = M[mod]
    off = dn.va2off(m, occ_va)
    lo = lit_start_off(m, off)
    hi = m['data'].find(b'\x00', off)
    lit = m['data'][lo:hi]
    lv, _ = dn.off2va(m, lo)
    xs = xrefs_exact(mod, lv)
    print(f'  lit {tag} {mod} {hex(occ_va)} -> start {hex(lv)} xrefs={[hex(x) for x in xs]} ctx={lit[:80]!r}', flush=True)
    return lv, xs

# ---- A: SetSignonState precise literals
print('=== A SetSignonState literals')
allx = []
for occ in [0x18053bde4, 0x18053be14, 0x1805418ef, 0x18055bcbf]:
    _, xs = show_lit('engine2', occ)
    allx += xs
print('  clusters from all SetSignonState literal xrefs:', sorted(set(allx)))

# ---- B: utf16 probe for absent strings
print('=== B utf16 probe')
for s in ['CAM_Think', 'ThinkReturn', 'TraceBullet', 'CheckJumpButton',
          'SetDynamicAttributeValue', 'ApplyMaterialVarsForBatch', 'MaterialVars', 'SoundChannel']:
    pat = b'\x00'.join(bytes([c]) for c in s.encode()) + b'\x00'
    for k, m in M.items():
        i = m['data'].find(pat)
        if i != -1:
            va, _ = dn.off2va(m, i)
            print(f'  utf16 "{s}" in {k} @ {hex(va)}')

# ---- C: client string dumps for missing anchors
print('=== C client string dumps')
cl = M['client']
def dump(mod, rx, tag, cap=25):
    m = M[mod]
    print(f'  -- {tag} ({mod})')
    c = 0
    for mt in re.finditer(rb'[\x20-\x7e]{6,}', m['data']):
        seg = mt.group()
        if re.search(rx, seg, re.I):
            va, _ = dn.off2va(m, mt.start())
            print(f'     {hex(va)} {seg[:90]!r}')
            c += 1
            if c >= cap: break

dump('client', rb'Trace', 'client trace*', 30)
dump('client', rb'jump', 'client jump*', 40)
dump('client', rb'Think', 'client think*', 30)
dump('client', rb'dynamicattr|itemattr|attribute', 'client attr*', 30)
dump('materialsystem2', rb'materialvar|matvar|batch|apply', 'ms2 var/batch/apply', 40)

# ---- D: exact literal xrefs for usable found strings
print('=== D exact literal xrefs')
for mod, occs in [('client', [0x181c0c534, 0x181c0c54d]),          # WaterJump (m_flWaterJumpTime)
                  ('client', [0x181d16ab2, 0x1822f8331]),          # NetworkedDynamicAttributes
                  ('server', [0x181799a78, 0x18179aa21, 0x18179aa59, 0x18179aa99])]:
    for occ in occs:
        show_lit(mod, occ)
print('done', flush=True)
