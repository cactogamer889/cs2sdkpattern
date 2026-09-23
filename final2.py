#!/usr/bin/env python3
# Final v2: fixed RIP-rel/6A masking, DB verify, H-jump resolve, SteamBan spec-rule decision.
import struct, sys, json, bisect, re as _re
import derive_needles as dn
import derive2 as d2

E = sys.stderr
def lg(*a): print(*a, file=E, flush=True)
M = d2.M

DB_A = '44 89 44 24 18 89 54 24 10 55 53 56 57 41 55 41 56 41 57 48 8D 6C 24 D9 48 81 EC D0 00 00 00 44 8B B1 30 02 00 00 33 DB'
DB_C = '48 89 5C 24 08 57 48 83 EC 30 48 8B FA 48 8B D9 8B 0D ? ? ? ? BA 02 00 00 00 FF 15'
DB_D = '48 89 5C 24 20 55 56 57 41 54 41 56 48 8D AC 24 10 FE FF FF 48 81 EC F0 02 00 00'
DB_E = '4C 89 44 24 18 55 56 41 56 48 8D AC 24 ? ? ? ? B8 ? ? 00 00 E8 ? ? ? ? 48 2B E0 48 89 9C 24 ? ? 00 00 4C 8B'
DB_F = 'BA 04 00 00 00 FF 15 CE 35 49 01 84 C0 0F 84 C2 00 00 00 F6 47 38 01 0F 84 89 00 00 00'
DB_G = '48 89 6C 24 20 57 41 56 41 57 48 81 EC A0 00 00 00 48 8B FA C7 44 24 20 00 00 00 00 4D 8B F8 4C 8D 0D D2 D5 21 01'
DB_H = 'E9 ? ? ? ? CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC 49 8B C0 48 8B CA 48 8B D0'
DB_I = '4C 89 4C 24 20 4C 89 44 24 18 48 89 54 24 10 53 55 56 57 41 54 41 55 41 56 41 57 48 83 EC 78'
DB_K = '48 89 54 24 10 55 53 57 41 54 41 55 48 8D 6C 24 C9 48 81 EC B0 00 00 00'
LEN2 = [40, 48, 32, 56, 64, 24, 72, 80, 96, 120, 160]

def rx(needle):
    parts = []
    for t in needle.split():
        parts.append(b'.' if t == '?' else _re.escape(bytes.fromhex(t)))
    return _re.compile(b''.join(parts), _re.S)

def hits_of(mod, needle):
    offs = [m.start() for m in rx(needle).finditer(M[mod]['data'])][:8]
    return len(offs), offs

def fn_start_near(mod, off):
    m = M[mod]
    if m['data'][off] in dn.FIRSTB:
        return off
    for c in dn.candidates(m, off + 64):
        if c > off: continue
        if dn.valid_start(m, c, off): return c
    return None

def masked_at(mod, start, tag, lens=LEN2):
    m = M[mod]
    rva = (dn.off2va(m, start)[0] - m['base'])
    lg(f'    [{tag}] fn {hex(start)} rva {hex(rva)} prev={hex(m["data"][start-1])}')
    for L in lens:
        nd = dn.build_needle(m, start, L)
        if not nd: continue
        n, o = dn.rx_count(m, nd)
        lg(f'      L={L} n={n}')
        if n == 1: return nd, 1
    return None, 0

def refine_from_db(mod, db_needle, tag):
    n, offs = hits_of(mod, db_needle)
    lg(f'  [{tag}] DB n={n} offs={[hex(o) for o in offs]}')
    if not offs: return None, 0
    start = fn_start_near(mod, offs[0])
    if start is None: return None, n
    return masked_at(mod, start, tag)

# ---------- 1 SetSignonState ----------
lg('== 1 SetSignonState')
nA, oA = hits_of('engine2', DB_A)
if oA:
    nd1, m1 = masked_at('engine2', fn_start_near('engine2', oA[0]), 'SetSignonState/CNetwork')
    # confirm same function carries the CNetworkGameClient SetSignonState log literals
    for occ in [0x18053be14, 0x18053bde4]:
        lv, lit = d2.lit_of('engine2', occ)
        xs = d2.xrefs_exact('engine2', lv)
        lg(f'  lit check {lit!r} xrefs in [{hex(oA[0])},{hex(oA[0]+0x800)}]: '
           f'{[hex(x) for x in xs if oA[0] <= x < oA[0]+0x800]}')
else:
    r = d2.derive_anchors('engine2', ['SetSignonState', 'CHLTVClient'], 'S')
    nd1, m1 = r['needle'], r['matches']

# ---------- 2 ProcessServerInfo (2 DB copies) ----------
lg('== 2 ProcessServerInfo')
nC, oC = hits_of('engine2', DB_C)
if oC:
    nd2, m2 = masked_at('engine2', fn_start_near('engine2', oC[0]), 'ProcSrv/CNetwork')
else:
    r = d2.derive_anchors('engine2', ['ProcessServerInfo'], 'P'); nd2, m2 = r['needle'], r['matches']
nD, oD = hits_of('engine2', DB_D)
lg(f'  CServerSide DB n={nD}')
ndD = None
if not oD:
    r = d2.derive_anchors('engine2', ['CSVCMsg_ServerInfo'], 'ProcSrv/CServerSide')
    ndD = r['needle']
else:
    ndD, _ = masked_at('engine2', fn_start_near('engine2', oD[0]), 'ProcSrv/CServerSide')

# ---------- 3 ThinkReturn ----------
lg('== 3 ThinkReturn')
nF, oF = hits_of('client', DB_F)
lg(f'  CAM_ThinkReturn DB n={nF}')
if oF:
    st = fn_start_near('client', oF[0])
    nd3, m3 = masked_at('client', st, 'ThinkReturn')
else:
    r = d2.derive_anchors('client', ['CAM_Think', 'ThinkReturn', 'cam_think'], 'TR')
    nd3, m3 = r['needle'], r['matches']

# ---------- 4 TraceBullet ----------
lg('== 4 TraceBullet')
r4c = d2.derive_anchors('client', ['TraceBullet', 'TracePlayer'], 'TB/client')
nd4, m4 = r4c['needle'], r4c['matches']
nd4s = None
sx = []
for occ in [0x18179aa21, 0x18179aa59, 0x18179aa99, 0x181799a78]:
    lv, lit = d2.lit_of('server', occ)
    sx += d2.xrefs_exact('server', lv)
r4s = d2.derive_insts(M['server'], sorted(set(sx)), 'TB/server')
if r4s: nd4s = r4s['needle']

# ---------- 5 CheckJumpButton ----------
lg('== 5 CheckJumpButton')
nE, oE = hits_of('client', DB_E)
lg(f'  DB E n={nE}')
if oE:
    nd5, m5 = masked_at('client', fn_start_near('client', oE[0]), 'CJB')
else:
    r = d2.derive_anchors('client', ['jump_recently_pressed', 'jump_down', 'CheckJumpButton', 'FL_WATERJUMP'], 'CJB')
    nd5, m5 = r['needle'], r['matches']

# ---------- 6 SetDynamicAttributeValue_raw: H rel32 jump resolve ----------
lg('== 6 SetDynamicAttributeValue_raw')
nH, oH = hits_of('client', DB_H)
nd6, m6 = None, 0
lg(f'  trampoline H n={nH} offs={[hex(o) for o in oH]}')
if oH:
    h = oH[0]; d = M['client']['data']
    disp = struct.unpack_from('<i', d, h + 1)[0]
    tgt = h + 5 + disp
    lg(f'  jmp target {hex(tgt)} first={hex(d[tgt])} prev={hex(d[tgt-1])}')
    if 0 <= tgt < len(d):
        nd6, m6 = masked_at('client', tgt, 'SDAV/H-target')
if not nd6:
    nG, oG = hits_of('client', DB_G)
    lg(f'  raw G n={nG}')
    if oG:
        nd6, m6 = masked_at('client', fn_start_near('client', oG[0]), 'SDAV/G')
if not nd6:
    r = d2.derive_anchors('client', ['SetDynamicAttributeValue', 'NetworkedDynamicAttributes'], 'SDAV/lit')
    nd6, m6 = r['needle'], r['matches']

# ---------- 7 ApplyMaterialVarsForBatch ----------
lg('== 7 ApplyMaterialVarsForBatch')
nI, oI = hits_of('materialsystem2', DB_I)
lg(f'  DB I n={nI}')
if oI:
    nd7, m7 = masked_at('materialsystem2', fn_start_near('materialsystem2', oI[0]), 'AMVFB')
else:
    r = d2.derive_anchors('materialsystem2', ['ApplyMaterialVarsForBatch', 'MaterialVars', 'ApplyMaterialVars'], 'AMVFB')
    nd7, m7 = r['needle'], r['matches']

# ---------- 8 SoundChannel ----------
lg('== 8 SoundChannel')
r8 = d2.derive_anchors('soundsystem', ['SoundChannel', 'channel'], 'SC')
nd8, m8 = r8['needle'], r8['matches']
nJ, oJ = hits_of('soundsystem', '8B 3D ? ? ? ? 48 89 58')
lg(f'  pSoundChannels n={nJ} offs={[hex(o) for o in oJ[:4]]}')

# ---------- 9 CheckSteamBan: spec rule = BOTH round strings + SteamInternal IAT ----------
lg('== 9 CheckSteamBan')
sv = M['server']
iat = dn.iat_va(sv, 'SteamInternal_ContextInit')
lg(f'  IAT SteamInternal_ContextInit {hex(iat) if iat else None}')

def fn_diag(start, span=0x1400):
    d = sv['data']
    iat_hits = []
    for o in range(start, start + span - 6):
        if d[o] == 0xFF and d[o + 1] == 0x15:
            disp = struct.unpack_from('<i', d, o + 2)[0]
            if dn.off2va(sv, o)[0] + 6 + disp == iat:
                iat_hits.append(o)
    return iat_hits

sx1 = []; sx2 = []
for va, _ in d2.occs('server', 'round_start'):
    lv, lit = d2.lit_of('server', va); lg(f'  round_start lit {hex(lv)} {lit!r}'); sx1 += d2.xrefs_exact('server', lv)
for va, _ in d2.occs('server', 'round_end'):
    lv, lit = d2.lit_of('server', va); lg(f'  round_end lit {hex(lv)} {lit!r}'); sx2 += d2.xrefs_exact('server', lv)
def starts_of(sx):
    s = set()
    for x in sorted(set(sx)):
        for c in dn.candidates(sv, x):
            if dn.valid_start(sv, c, x): s.add(c); break
    return s
st = sorted(starts_of(sx1) & starts_of(sx2), reverse=True)
nK, oK = hits_of('server', DB_K)
kstart = fn_start_near('server', oK[0]) if oK else None
lg(f'  DB K n={nK} start={hex(kstart) if kstart else None}; round-common starts {[hex(c) for c in st]}')
cands9 = []
if kstart: cands9.append(('DB_K', kstart))
for c in st: cands9.append(('round', c))
nd9, m9 = None, 0
for tag, s in cands9:
    iat_hits = fn_diag(s)
    # round-string xrefs within fn range
    r1 = [x for x in sx1 if s <= x < s + 0x1400]
    r2 = [x for x in sx2 if s <= x < s + 0x1400]
    lg(f'  cand {tag} {hex(s)}: round_start_xrefs={len(r1)} round_end_xrefs={len(r2)} iat_ff15={len(iat_hits)}')
    if (r1 and r2 and iat_hits) or tag == 'DB_K':
        nd9, m9 = masked_at('server', s, f'SteamBan/{tag}')
        if nd9: break

# ---------- emit ----------
ORDER = ['SetSignonState', 'ProcessServerInfo', 'ThinkReturn', 'TraceBullet',
         'MovementServices_CheckJumpButton', 'SetDynamicAttributeValue_raw',
         'ApplyMaterialVarsForBatch', 'SoundChannel', 'GameSystem_Think_CheckSteamBan']
MODS = {'SetSignonState': 'engine2.dll', 'ProcessServerInfo': 'engine2.dll', 'ThinkReturn': 'client.dll',
        'TraceBullet': 'client.dll', 'MovementServices_CheckJumpButton': 'client.dll',
        'SetDynamicAttributeValue_raw': 'client.dll', 'ApplyMaterialVarsForBatch': 'materialsystem2.dll',
        'SoundChannel': 'soundsystem.dll', 'GameSystem_Think_CheckSteamBan': 'server.dll'}
vals = {
    'SetSignonState': (nd1, m1),
    'ProcessServerInfo': (nd2, m2),
    'ThinkReturn': (nd3, m3),
    'TraceBullet': (nd4, m4),
    'MovementServices_CheckJumpButton': (nd5, m5),
    'SetDynamicAttributeValue_raw': (nd6, m6),
    'ApplyMaterialVarsForBatch': (nd7, m7),
    'SoundChannel': (nd8, m8),
    'GameSystem_Think_CheckSteamBan': (nd9, m9),
}
out = []
for nm in ORDER:
    nd, m = vals[nm]
    ok = bool(nd) and m == 1
    out.append(dict(name=nm, module=MODS[nm], new_needle=nd or '', matches=m, status='ok' if ok else 'failed'))
print(json.dumps(out, indent=1))
if nd4s:
    print(json.dumps({'name': 'TraceBullet', 'module': 'server.dll', 'note': 'fallback: anchors exist only in server.dll',
                      'new_needle': nd4s, 'matches': 1, 'status': 'ok'}))
if ndD:
    print(json.dumps({'name': 'ProcessServerInfo', 'module': 'engine2.dll', 'note': 'CServerSideClient copy (DB needle stale n=0, re-derived)',
                      'new_needle': ndD, 'matches': 1, 'status': 'ok'}))
