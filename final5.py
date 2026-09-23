#!/usr/bin/env python3
# standalone: server TraceBullet — prefer true prologue start (stack-frame first insn)
import struct, sys, json
import derive_needles as dn
import derive2 as d2

E = sys.stderr
def lg(*a): print(*a, file=E, flush=True)
M = d2.M
LEN = [40, 48, 32, 56, 64, 24, 72, 80, 96, 120, 160, 192, 256]

def prolog_ok(m, c):
    ins = list(dn.MD.disasm(m['data'][c:c + 24], c))
    if not ins: return False
    i0 = ins[0]; s = i0.mnemonic
    if s in ('push', 'sub', 'endbr64'): return True
    if s in ('mov', 'lea') and ('sp' in i0.op_str): return True  # rsp/rbp arg-save or frame lea
    return False

def start_of(mod, xref, back=0x4000):
    m = M[mod]; first = None
    for c in dn.candidates(m, xref, back):
        if first is not None and c < first - 0x1000: break
        if not dn.valid_start(m, c, xref): continue
        if first is None: first = c
        if (m['data'][c - 1] == 0xCC or prolog_ok(m, c)) and prolog_ok(m, c):
            return c
    return first

def masked(mod, start, tag):
    m = M[mod]
    rva = (dn.off2va(m, start)[0] - m['base'])
    lg(f'  [{tag}] fn {hex(start)} rva {hex(rva)} prev={hex(m["data"][start-1])}')
    for L in LEN:
        nd = dn.build_needle(m, start, L)
        if not nd: continue
        n, _ = dn.rx_count(m, nd)
        lg(f'    L={L} n={n}')
        if n == 1: return nd, 1
    return None, 0

errs = []
for occ in [0x18179aa21, 0x18179aa59, 0x18179aa99]:
    lv, lit = d2.lit_of('server', occ)
    errs += d2.xrefs_exact('server', lv)
nd, m = None, 0
for x in sorted(set(errs)):
    st = start_of('server', x)
    if st is None: continue
    nd, m = masked('server', st, f'TB/x{hex(x)}')
    if nd: break
print(json.dumps(dict(name='TraceBullet', module='server.dll',
                      note='anchors exist only in server.dll; fn xrefs Instance.TraceBullet bad-arg messages',
                      new_needle=nd or '', matches=m, status='ok' if nd else 'failed')))
