#!/usr/bin/env python3
# Final v3: CC-preferred function starts, exact round event-name lits + IAT rule for SteamBan.
import struct, sys, json, re as _re
import derive_needles as dn
import derive2 as d2

E = sys.stderr
def lg(*a): print(*a, file=E, flush=True)
M = d2.M
LEN = [40, 48, 32, 56, 64, 24, 72, 80, 96, 120, 160, 192]

DB_A = '44 89 44 24 18 89 54 24 10 55 53 56 57 41 55 41 56 41 57 48 8D 6C 24 D9 48 81 EC D0 00 00 00 44 8B B1 30 02 00 00 33 DB'
DB_C = '48 89 5C 24 08 57 48 83 EC 30 48 8B FA 48 8B D9 8B 0D ? ? ? ? BA 02 00 00 00 FF 15'
DB_H = 'E9 ? ? ? ? CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC 49 8B C0 48 8B CA 48 8B D0'
DB_K = '48 89 54 24 10 55 53 57 41 54 41 55 48 8D 6C 24 C9 48 81 EC B0 00 00 00'

def rx(needle):
    parts = []
    for t in needle.split():
        parts.append(b'.' if t == '?' else _re.escape(bytes.fromhex(t)))
    return _re.compile(b''.join(parts), _re.S)

def hits_of(mod, needle):
    offs = [m.start() for m in rx(needle).finditer(M[mod]['data'])][:8]
    return len(offs), offs

def cc_start(mod, xref, back=0x4000):
    m = M[mod]
    first_valid = None
    for c in dn.candidates(m, xref, back):  # desc: nearest first
        if first_valid is not None and c < first_valid - 0x800: break
        if not dn.valid_start(m, c, xref): continue
        if first_valid is None: first_valid = c
        if m['data'][c - 1] == 0xCC: return c
    return first_valid

def masked(mod, start, tag):
    m = M[mod]
    rva = (dn.off2va(m, start)[0] - m['base'])
    lg(f'    [{tag}] fn {hex(start)} rva {hex(rva)} prev={hex(m["data"][start-1])}')
    for L in LEN:
        nd = dn.build_needle(m, start, L)
        if not nd: continue
        n, _ = dn.rx_count(m, nd)
        lg(f'      L={L} n={n}')
        if n == 1: return nd, 1
    return None, 0

SUMMARY = []

# ---- 1 SetSignonState ----
nA, oA = hits_of('engine2', DB_A)
nd1, m1 = (None, 0)
if oA:
    nd1, m1 = masked('engine2', oA[0], 'SetSignonState')
    for occ in [0x18053be14, 0x18053bde4]:
        lv, lit = d2.lit_of('engine2', occ)
        xs = [x for x in d2.xrefs_exact('engine2', lv) if oA[0] <= x < oA[0] + 0x1000]
        lg(f'  lit {lit!r} xrefs-in-fn {[hex(x) for x in xs]}')

# ---- 2 ProcessServerInfo ----
nC, oC = hits_of('engine2', DB_C)
nd2, m2 = (None, 0)
if oC:
    nd2, m2 = masked('engine2', oC[0], 'ProcessServerInfo')

# ---- 3 ThinkReturn ----
r = d2.derive_anchors('client', ['CAM_Think', 'ThinkReturn', 'cam_think'], 'ThinkReturn')
nd3, m3 = r['needle'], r['matches']

# ---- 4 TraceBullet ----
r4c = d2.derive_anchors('client', ['TraceBullet', 'TracePlayer'], 'TB-client')
nd4, m4 = r4c['needle'], r4c['matches']
sx = []
for occ in [0x18179aa21, 0x18179aa59, 0x18179aa99, 0x181799a78]:
    lv, lit = d2.lit_of('server', occ)
    sx += d2.xrefs_exact('server', lv)
nd4s, m4s = None, 0
for x in sorted(set(sx)):  # prefer fns xrefing the error strings (0x261683..0x2616bf cluster)
    st = cc_start('server', x)
    if st is None: continue
    nd, mm = masked('server', st, f'TB-server/x{hex(x)}')
    if nd: nd4s, m4s = nd, mm; break

# ---- 5 CheckJumpButton ----
nd5, m5 = None, 0
r = d2.occs('client', 'jump_recently_pressed')
if r:
    lv, lit = d2.lit_of('client', r[0][0])
    xs = d2.xrefs_exact('client', lv)
    lg(f'  CJB lit {lit!r} xrefs {[hex(x) for x in xs]}')
    for x in xs:
        st = cc_start('client', x)
        if st is None: continue
        nd5, m5 = masked('client', st, 'CJB')
        if nd5: break

# ---- 6 SetDynamicAttributeValue_raw (H trampoline -> target prologue) ----
nH, oH = hits_of('client', DB_H)
nd6, m6 = None, 0
lg(f'  H trampoline n={nH} offs={[hex(o) for o in oH]}')
if oH:
    h = oH[0]; d = M['client']['data']
    tgt = h + 5 + struct.unpack_from('<i', d, h + 1)[0]
    lg(f'  jmp target {hex(tgt)} first={hex(d[tgt])} prev={hex(d[tgt-1])}')
    nd6, m6 = masked('client', tgt, 'SDAV')
if not nd6:
    r = d2.derive_anchors('client', ['NetworkedDynamicAttributes'], 'SDAV-lit')
    nd6, m6 = r['needle'], r['matches']

# ---- 7 ApplyMaterialVarsForBatch ----
r = d2.derive_anchors('materialsystem2', ['ApplyMaterialVarsForBatch', 'MaterialVars', 'ApplyMaterialVars'], 'AMVFB')
nd7, m7 = r['needle'], r['matches']

# ---- 8 SoundChannel ----
nd8, m8 = None, 0
r8 = d2.occs('soundsystem', 'channel')
for va, sec in r8:
    lv, lit = d2.lit_of('soundsystem', va)
    xs = d2.xrefs_exact('soundsystem', lv)
    if not xs: continue
    lg(f'  SC lit {hex(lv)} {lit!r} xrefs {[hex(x) for x in xs]}')
    for x in xs:
        st = cc_start('soundsystem', x)
        if st is None: continue
        nd8, m8 = masked('soundsystem', st, 'SoundChannel')
        if nd8: break
    if nd8: break

# ---- 9 CheckSteamBan: exact event-name lits, BOTH + Steam IAT, DB_K fallback ----
sv = M['server']; d = sv['data']
iat = dn.iat_va(sv, 'SteamInternal_ContextInit')
lg(f'  IAT {hex(iat) if iat else None}')

def exact_lit_xrefs(s):
    out = []
    for va, sec in d2.occs('server', s, cap=8):
        lv, lit = d2.lit_of('server', va)
        if lit.rstrip(b'\n') == s.encode() or lit == s.encode():
            out += d2.xrefs_exact('server', lv)
            lg(f'  exact "{s}" lit {hex(lv)} xrefs {[hex(x) for x in d2.xrefs_exact("server", lv)]}')
    return sorted(set(out))

x_rs = exact_lit_xrefs('round_start')
x_re = exact_lit_xrefs('round_end')

def fn_ok(start, span=0x3000):
    r1 = [x for x in x_rs if start <= x < start + span]
    r2 = [x for x in x_re if start <= x < start + span]
    ih = []
    for o in range(start, start + span - 6):
        if d[o] == 0xFF and d[o + 1] == 0x15:
            disp = struct.unpack_from('<i', d, o + 2)[0]
            if dn.off2va(sv, o)[0] + 6 + disp == iat: ih.append(o)
    return len(r1), len(r2), len(ih)

# candidate starts: cc-preferred starts of both xref sets, plus intersection
cand_starts = []
for x in x_rs + x_re:
    st = cc_start('server', x)
    if st: cand_starts.append(st)
nK, oK = hits_of('server', DB_K)
kst = None
if oK:
    kst = oK[0] if d[oK[0]] in dn.FIRSTB else cc_start('server', oK[0])
    if kst != oK[0]: kst = oK[0] if d[oK[0]] in dn.FIRSTB else kst
cand9 = []
for st in sorted(set(cand_starts), reverse=True):
    a, b, c = fn_ok(st)
    lg(f'  cand9 {hex(st)}: rs={a} re={b} iat={c}')
    if a and b and c:
        cand9.append(st)
nd9, m9 = None, 0
for st in cand9:
    nd9, m9 = masked('server', st, 'SteamBan/spec')
    if nd9: break
if not nd9 and kst:
    a, b, c = fn_ok(kst)
    lg(f'  DB_K start {hex(kst)}: rs={a} re={b} iat={c} n={nK}')
    nd9, m9 = masked('server', kst, 'SteamBan/DB')

# ---- emit ----
ORDER = [('SetSignonState', 'engine2.dll', nd1, m1),
         ('ProcessServerInfo', 'engine2.dll', nd2, m2),
         ('ThinkReturn', 'client.dll', nd3, m3),
         ('TraceBullet', 'client.dll', nd4, m4),
         ('MovementServices_CheckJumpButton', 'client.dll', nd5, m5),
         ('SetDynamicAttributeValue_raw', 'client.dll', nd6, m6),
         ('ApplyMaterialVarsForBatch', 'materialsystem2.dll', nd7, m7),
         ('SoundChannel', 'soundsystem.dll', nd8, m8),
         ('GameSystem_Think_CheckSteamBan', 'server.dll', nd9, m9)]
out = []
sf = open('final_summary.txt', 'w', encoding='utf-8')
for nm, mod, nd, m in ORDER:
    ok = bool(nd) and m == 1
    out.append(dict(name=nm, module=mod, new_needle=nd or '', matches=m, status='ok' if ok else 'failed'))
    sf.write(f'{nm}|{mod}|{"OK" if ok else "FAILED"}|n={m}|{nd or "-"}\n')
if nd4s:
    sf.write(f'TraceBullet(server-fallback)|server.dll|OK|n=1|{nd4s}\n')
sf.close()
print(json.dumps(out, indent=1))
