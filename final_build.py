#!/usr/bin/env python3
# Final: verify DB needles vs FILE, re-extract + mask prologue, n==1 verify, emit JSON.
# All diagnostics -> stderr; stdout = pure JSON.
import struct, sys, json, bisect
import derive_needles as dn
import derive2 as d2

E = sys.stderr
def lg(*a): print(*a, file=E, flush=True)
M = d2.M

DB = [
    ('A_SignonCNetwork',  'engine2',        '44 89 44 24 18 89 54 24 10 55 53 56 57 41 55 41 56 41 57 48 8D 6C 24 D9 48 81 EC D0 00 00 00 44 8B B1 30 02 00 00 33 DB'),
    ('B_SignonHLTV',      'engine2',        '40 55 53 41 55 41 56 41 57 48 8D 6C 24 C9 48 81 EC E0 00 00 00 45 8B E8 8B DA 4C 8B F9 45 33 F6'),
    ('C_ProcSrvCNet',     'engine2',        '48 89 5C 24 08 57 48 83 EC 30 48 8B FA 48 8B D9 8B 0D ? ? ? ? BA 02 00 00 00 FF 15'),
    ('D_ProcSrvSrvSide',  'engine2',        '48 89 5C 24 20 55 56 57 41 54 41 56 48 8D AC 24 10 FE FF FF 48 81 EC F0 02 00 00'),
    ('E_CheckJumpButton', 'client',         '4C 89 44 24 18 55 56 41 56 48 8D AC 24 ? ? ? ? B8 ? ? 00 00 E8 ? ? ? ? 48 2B E0 48 89 9C 24 ? ? 00 00 4C 8B'),
    ('F_CAMThinkReturn',  'client',         'BA 04 00 00 00 FF 15 CE 35 49 01 84 C0 0F 84 C2 00 00 00 F6 47 38 01 0F 84 89 00 00 00'),
    ('G_SDAVraw',         'client',         '48 89 6C 24 20 57 41 56 41 57 48 81 EC A0 00 00 00 48 8B FA C7 44 24 20 00 00 00 00 4D 8B F8 4C 8D 0D D2 D5 21 01'),
    ('H_SDAVtramp',       'client',         'E9 ? ? ? ? CC CC CC CC CC CC CC CC CC CC CC CC CC CC CC 49 8B C0 48 8B CA 48 8B D0'),
    ('I_ApplyMatVars',    'materialsystem2','4C 89 4C 24 20 4C 89 44 24 18 48 89 54 24 10 53 55 56 57 41 54 41 55 41 56 41 57 48 83 EC 78'),
    ('J_pSoundChannels',  'soundsystem',    '8B 3D ? ? ? ? 48 89 58'),
    ('K_SteamBanDB',      'server',         '48 89 54 24 10 55 53 57 41 54 41 55 48 8D 6C 24 C9 48 81 EC B0 00 00 00'),
    ('L_SteamBanSpec',    'server',         '40 56 57 41 56 41 57 48 83 EC ? 48 8B 02'),
]

def hits_of(mod, needle):
    n, first = dn.rx_count(M[mod], needle)
    # collect up to 8 hit offsets
    import re as _re
    parts = []
    for t in needle.split():
        parts.append(b'.' if t == '?' else _re.escape(bytes.fromhex(t)))
    rx = _re.compile(b''.join(parts), _re.S)
    offs = [m.start() for m in rx.finditer(M[mod]['data'])][:8]
    return n, offs

def fn_start_near(mod, off):
    """true function start at/near off: candidate at off itself if prologue-ish, else back-search"""
    m = M[mod]
    if m['data'][off] in dn.FIRSTB:
        return off
    for c in dn.candidates(m, off + 64):
        if c > off: continue
        if dn.valid_start(m, c, off):
            return c
    return None

def refine(mod, db_needle, tag):
    """verify db needle, then re-extract masked prologue; n==1 -> new needle"""
    n, offs = hits_of(mod, db_needle)
    lg(f'  [{tag}] DB needle n={n} offs={[hex(o) for o in offs]}')
    if n == 0:
        return None, n
    for hit in offs:
        start = fn_start_near(mod, hit)
        if start is None: continue
        rva = (dn.off2va(M[mod], start)[0] - M[mod]['base'])
        lg(f'  [{tag}] hit {hex(hit)} -> fn start {hex(start)} rva {hex(rva)} prev_byte={hex(M[mod]["data"][start-1])}')
        for L in dn.LENGTHS:
            nd = dn.build_needle(M[mod], start, L)
            if not nd: continue
            n2, o2 = dn.rx_count(M[mod], nd)
            if n2 == 1:
                lg(f'  [{tag}] masked L={L} n=1')
                return nd, 1
        lg(f'  [{tag}] masked re-extract not unique; keep DB needle as-is')
        return db_needle, n
    return None, n

def fn_strings(mod, start, span=0x700):
    m = M[mod]; T = d2.targets(mod); d = m['data']
    i = bisect.bisect_left(T, (start,)); seen = set(); out = []
    while i < len(T) and T[i][1] < start + span:
        tgt, inst = T[i][0], T[i][1]
        if start <= inst < start + span and tgt not in seen:
            seen.add(tgt)
            off = dn.va2off(m, tgt)
            if off is not None:
                seg = d[off:off + 64]; e = seg.find(b'\x00')
                if 2 < e and all(32 <= c < 127 for c in seg[:e]):
                    out.append(seg[:e].decode())
        i += 1
    lg(f'  [{mod} @{hex(start)}] str-refs: {out[:8]}')
    return out

# ---------- verify all DB needles ----------
lg('== DB needle verification')
V = {}
for tag, mod, nd in DB:
    n, offs = hits_of(mod, nd)
    V[tag] = (n, offs)
    lg(f'  {tag} ({mod}): n={n} offs={[hex(o) for o in offs[:4]]}')

res = {}

# 1 SetSignonState
lg('== 1 SetSignonState')
if V['A_SignonCNetwork'][0] >= 1:
    nd, n = refine('engine2', DB[0][2], 'SetSignonState')
    res['SetSignonState'] = dict(needle=nd, matches=n, status='ok' if nd else 'failed')
    if nd: fn_strings('engine2', fn_start_near('engine2', V['A_SignonCNetwork'][1][0]))
else:
    r = d2.derive_anchors('engine2', ['SetSignonState', 'CHLTVClient'], 'SetSignonState')
    res['SetSignonState'] = r
lg(f'  HLTV copy (B) n={V["B_SignonHLTV"][0]}')

# 2 ProcessServerInfo (2 DB copies)
lg('== 2 ProcessServerInfo')
nd_c, n_c = refine('engine2', DB[2][2], 'CNetwork') if V['C_ProcSrvCNet'][0] else (None, 0)
if nd_c:
    res['ProcessServerInfo'] = dict(needle=nd_c, matches=n_c, status='ok')
else:
    res['ProcessServerInfo'] = d2.derive_anchors('engine2', ['ProcessServerInfo'], 'ProcessServerInfo')
lg(f'  CServerSideClient copy (D) n={V["D_ProcSrvSrvSide"][0]}')
if V['D_ProcSrvSrvSide'][0] == 1:
    nd_d, n_d = refine('engine2', DB[3][2], 'CServerSide')
    lg(f'  CServerSide refined: {nd_d}')
    res['_ProcessServerInfo_CServerSideClient'] = dict(needle=nd_d, matches=n_d, status='ok' if nd_d else 'failed')

# 3 ThinkReturn (CAM_ThinkReturn)
lg('== 3 ThinkReturn')
if V['F_CAMThinkReturn'][0] >= 1:
    nd, n = refine('client', DB[5][2], 'ThinkReturn')
    res['ThinkReturn'] = dict(needle=nd, matches=n, status='ok' if nd else 'failed')
    if nd: fn_strings('client', fn_start_near('client', V['F_CAMThinkReturn'][1][0]), 0x900)
else:
    res['ThinkReturn'] = d2.derive_anchors('client', ['CAM_Think', 'ThinkReturn'], 'ThinkReturn')

# 4 TraceBullet: absent in client; server copy derived for reference
lg('== 4 TraceBullet')
r_client = d2.derive_anchors('client', ['TraceBullet', 'TracePlayer'], 'TraceBullet/client')
res['TraceBullet'] = r_client
sx = []
for occ in [0x18179aa21, 0x18179aa59, 0x18179aa99, 0x181799a78]:
    lv, lit = d2.lit_of('server', occ)
    sx += d2.xrefs_exact('server', lv)
srv = d2.derive_insts(M['server'], sorted(set(sx)), 'TraceBullet/server')
if srv:
    fn_strings('server', dn.va2off(M['server'], dn.va2off and 0) or 0, 0) if False else None
    res['_TraceBullet_server'] = dict(needle=srv['needle'], matches=1, status='ok')

# 5 CheckJumpButton
lg('== 5 CheckJumpButton')
if V['E_CheckJumpButton'][0] >= 1:
    nd, n = refine('client', DB[4][2], 'CJB')
    res['MovementServices_CheckJumpButton'] = dict(needle=nd, matches=n, status='ok' if nd else 'failed')
    if nd: fn_strings('client', fn_start_near('client', V['E_CheckJumpButton'][1][0]), 0x900)
else:
    r = d2.derive_anchors('client', ['jump_recently_pressed', 'jump_down'], 'CJB/lit')
    res['MovementServices_CheckJumpButton'] = r

# 6 SetDynamicAttributeValue_raw
lg('== 6 SetDynamicAttributeValue_raw')
if V['G_SDAVraw'][0] >= 1:
    nd, n = refine('client', DB[6][2], 'SDAVraw')
    res['SetDynamicAttributeValue_raw'] = dict(needle=nd, matches=n, status='ok' if nd else 'failed')
    if nd: fn_strings('client', fn_start_near('client', V['G_SDAVraw'][1][0]), 0x800)
else:
    res['SetDynamicAttributeValue_raw'] = d2.derive_anchors('client', ['SetDynamicAttributeValue', 'NetworkedDynamicAttributes'], 'SDAV')
lg(f'  trampoline SetDynamicAttributeValue (H) n={V["H_SDAVtramp"][0]}')

# 7 ApplyMaterialVarsForBatch
lg('== 7 ApplyMaterialVarsForBatch')
if V['I_ApplyMatVars'][0] >= 1:
    nd, n = refine('materialsystem2', DB[8][2], 'AMVFB')
    res['ApplyMaterialVarsForBatch'] = dict(needle=nd, matches=n, status='ok' if nd else 'failed')
    if nd: fn_strings('materialsystem2', fn_start_near('materialsystem2', V['I_ApplyMatVars'][1][0]), 0x800)
else:
    res['ApplyMaterialVarsForBatch'] = d2.derive_anchors('materialsystem2', ['ApplyMaterialVarsForBatch', 'MaterialVars'], 'AMVFB')

# 8 SoundChannel — sanity both candidates + DB pSoundChannels stats
lg('== 8 SoundChannel')
fn_strings('soundsystem', 0x333800, 0x500)
fn_strings('soundsystem', 0x334f80, 0x500)
r8 = d2.derive_anchors('soundsystem', ['SoundChannel', 'channel'], 'SoundChannel')
res['SoundChannel'] = r8
lg(f'  pSoundChannels (J) n={V["J_pSoundChannels"][0]} offs={[hex(o) for o in V["J_pSoundChannels"][1]]}')

# 9 CheckSteamBan
lg('== 9 CheckSteamBan')
if V['K_SteamBanDB'][0] >= 1:
    nd, n = refine('server', DB[10][2], 'SteamBan')
    res['GameSystem_Think_CheckSteamBan'] = dict(needle=nd, matches=n, status='ok' if nd else 'failed')
    if nd: fn_strings('server', fn_start_near('server', V['K_SteamBanDB'][1][0]), 0x800)
else:
    # spec fallback: dual round_start/round_end function
    r = dict(needle=None, matches=0, status='failed')
    sx1 = []; sx2 = []
    for va, _ in d2.occs('server', 'round_start'):
        lv, _lit = d2.lit_of('server', va); sx1 += d2.xrefs_exact('server', lv)
    for va, _ in d2.occs('server', 'round_end'):
        lv, _lit = d2.lit_of('server', va); sx2 += d2.xrefs_exact('server', lv)
    st1 = set(); st2 = set()
    for x in sorted(set(sx1)):
        for c in dn.candidates(M['server'], x):
            if dn.valid_start(M['server'], c, x): st1.add(c); break
    for x in sorted(set(sx2)):
        for c in dn.candidates(M['server'], x):
            if dn.valid_start(M['server'], c, x): st2.add(c); break
    for s in sorted(st1 & st2, reverse=True):
        for L in dn.LENGTHS:
            nd = dn.build_needle(M['server'], s, L)
            if not nd: continue
            n2, _ = dn.rx_count(M['server'], nd)
            if n2 == 1:
                r = dict(needle=nd, matches=1, status='ok'); break
        if r['status'] == 'ok': break
    res['GameSystem_Think_CheckSteamBan'] = r

ORDER = ['SetSignonState', 'ProcessServerInfo', 'ThinkReturn', 'TraceBullet',
         'MovementServices_CheckJumpButton', 'SetDynamicAttributeValue_raw',
         'ApplyMaterialVarsForBatch', 'SoundChannel', 'GameSystem_Think_CheckSteamBan']
MODS_OF = {'SetSignonState': 'engine2.dll', 'ProcessServerInfo': 'engine2.dll', 'ThinkReturn': 'client.dll',
           'TraceBullet': 'client.dll', 'MovementServices_CheckJumpButton': 'client.dll',
           'SetDynamicAttributeValue_raw': 'client.dll', 'ApplyMaterialVarsForBatch': 'materialsystem2.dll',
           'SoundChannel': 'soundsystem.dll', 'GameSystem_Think_CheckSteamBan': 'server.dll'}
out = []
for nm in ORDER:
    r = res.get(nm, dict(needle=None, matches=0, status='failed'))
    out.append(dict(name=nm, module=MODS_OF[nm], new_needle=r['needle'] or '',
                    matches=r['matches'], status=r['status']))
print(json.dumps(out, indent=1))
for k in ('_ProcessServerInfo_CServerSideClient', '_TraceBullet_server'):
    if k in res and res[k].get('needle'):
        print(json.dumps({k: res[k]}))
