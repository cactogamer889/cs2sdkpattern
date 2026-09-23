#!/usr/bin/env python3
import struct, re, bisect, sys
import derive_needles as dn

M = {k: dn.load(p) for k, p in dn.MODS.items()}

def all_targets(m):
    """sorted list of (target_va, inst_off) for every rip-rel LEA/MOV in .text"""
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

print('building target tables...', flush=True)
T = {}
for k, m in M.items():
    T[k] = all_targets(m)
    print(k, 'targets', len(T[k]), flush=True)

def window_xrefs(mod, va, lo=-0x120, hi=0x0):
    ts = T[mod]
    i = bisect.bisect_left(ts, (va + lo,))
    res = []
    while i < len(ts) and ts[i][0] <= va + hi:
        res.append(ts[i]); i += 1
    return res

def probe_str(s, mods=None, win=True):
    print(f'--- "{s}"', flush=True)
    for k in (mods or M):
        m = M[k]
        occs = []
        b = s.encode(); i = m['data'].find(b)
        while i != -1:
            va, sec = dn.off2va(m, i)
            if va: occs.append((va, sec['name']))
            i = m['data'].find(b, i + 1)
        if not occs:
            print(f'  {k}: absent'); continue
        for va, sec in occs[:8]:
            line = f'  {k}: {hex(va)}/{sec}'
            if win:
                wx = window_xrefs(k, va)
                line += ' xrefs=' + str([(hex(t), hex(o)) for t, o in wx[:6]])
            print(line, flush=True)

# anchors with occ but no direct xref / absent — probe windows + fragments
for s in ['SetSignonState', 'signon_state', 'CAM_Think', 'ThinkReturn', 'TraceBullet',
          'CheckJumpButton', 'FL_WATERJUMP', 'WaterJump', 'SetDynamicAttributeValue',
          'NetworkedDynamicAttributes', 'ApplyMaterialVarsForBatch', 'MaterialVars']:
    probe_str(s)
# loose fragments across all modules
for frag in ['tracebullet', 'cam_think', 'thinkreturn', 'checkjump', 'waterjump',
             'dynamicattribute', 'attributevalue', 'materialvars', 'applymaterialvars', 'signonstate']:
    fb = frag.encode()
    hits = []
    for k, m in M.items():
        d = m['data'].lower(); i = d.find(fb)
        c = 0
        while i != -1 and c < 6:
            va, sec = dn.off2va(m, i)
            ctx = m['data'][max(0, i - 24):i + 48]
            hits.append((k, hex(va) if va else '?', ctx))
            c += 1
            i = d.find(fb, i + 1)
    print(f'fragment "{frag}": {len(hits)} shown')
    for h in hits[:6]:
        print('   ', h[0], h[1], repr(h[2]))
