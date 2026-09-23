#!/usr/bin/env python3
# Final pass: literal-aware anchors + convar 2-hop chain, n==1 whole-file verify.
import struct, re, bisect, json, sys
import derive_needles as dn

M = {k: dn.load(p) for k, p in dn.MODS.items()}
T = {}

def targets(mod):
    if mod in T: return T[mod]
    m = M[mod]; out = []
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
    out.sort(); T[mod] = out
    return out

def xrefs_exact(mod, va):
    ts = targets(mod)
    i = bisect.bisect_left(ts, (va,)); out = []
    while i < len(ts) and ts[i][0] == va:
        out.append(ts[i][1]); i += 1
    return sorted(set(out))

def occs(mod, s, cap=40):
    m = M[mod]; b = s.encode(); res = []; i = m['data'].find(b)
    while i != -1 and len(res) < cap:
        va, sec = dn.off2va(m, i)
        if va: res.append((va, sec['name']))
        i = m['data'].find(b, i + 1)
    return res

def lit_of(mod, occ_va):
    m = M[mod]; off = dn.va2off(m, occ_va)
    if off is None: return None, b''
    lo = m['data'].rfind(b'\x00', 0, off) + 1
    hi = m['data'].find(b'\x00', off)
    lv, _ = dn.off2va(m, lo)
    return lv, m['data'][lo:hi][:110]

def derive_insts(m, insts, tag):
    seen = set()
    for x in insts:
        for cand in dn.candidates(m, x):
            if cand in seen: continue
            if not dn.valid_start(m, cand, x): continue
            seen.add(cand)
            for L in dn.LENGTHS:
                nd = dn.build_needle(m, cand, L)
                if not nd: continue
                n, off = dn.rx_count(m, nd)
                rva = (dn.off2va(m, off)[0] - m['base']) if off is not None else None
                print(f'    [{tag}] cand={hex(cand)} L={L} n={n} rva={hex(rva) if rva else None}', flush=True)
                if n == 1:
                    return dict(needle=nd, matches=1, status='ok', off=off, anchor=tag)
    return None

def derive_anchors(mod, anchors, tag, prefer=lambda lit: True):
    """exact-literal xrefs first, window fallback; first n==1 wins"""
    m = M[mod]
    for a in anchors:
        os_ = occs(mod, a)
        if not os_:
            print(f'  {tag}: anchor "{a}" absent'); continue
        # order lits by preference
        entries = []
        for va, sec in os_:
            lv, lit = lit_of(mod, va)
            xs = xrefs_exact(mod, lv)
            entries.append((0 if prefer(lit) else 1, va, lv, lit, xs))
        entries.sort(key=lambda e: e[0])
        for _, va, lv, lit, xs in entries:
            print(f'  {tag}: "{a}" occ {hex(va)} lit={hex(lv)} xrefs={[hex(x) for x in xs]} ctx={lit!r}', flush=True)
            if not xs: continue
            r = derive_insts(m, xs, tag)
            if r: return r
    return dict(needle=None, matches=0, status='failed')

def convar_users(mod, name):
    """2-hop: convar name string -> descriptor object (qword ptr) -> code rip-rel xrefs to object"""
    m = M[mod]
    o = occs(mod, name)
    if not o: print(f'    convar "{name}" absent'); return []
    lv, lit = lit_of(mod, o[0][0])
    ptr = struct.pack('<Q', lv)
    xs = []
    d = m['data']; i = d.find(ptr)
    while i != -1:
        va, _ = dn.off2va(m, i)
        if va: xs += xrefs_exact(mod, va)
        i = d.find(ptr, i + 1)
    print(f'    convar "{name}" lit={hex(lv)} users xrefs={[hex(x) for x in sorted(set(xs))][:10]}', flush=True)
    return sorted(set(xs))

def entry(name, module, r):
    return dict(name=name, module=module, new_needle=r['needle'] or '',
                matches=r['matches'], status=r['status'])

def main():
    out = []

    # 1 SetSignonState — CNetworkGameClient::SetSignonState via its own log literals
    print('== 1 SetSignonState')
    r = None
    cnet_x = []
    for occ in [0x18053be14, 0x18053bde4]:  # start %i / end %i
        lv, lit = lit_of('engine2', occ)
        xs = xrefs_exact('engine2', lv)
        print(f'  CNetwork lit {hex(lv)} {lit!r} xrefs={[hex(x) for x in xs]}')
        cnet_x += xs
    if cnet_x:
        r = derive_insts(M['engine2'], sorted(set(cnet_x)), 'SetSignonState/CNetwork')
    if not r:
        r = derive_anchors('engine2', ['SetSignonState', 'CHLTVClient', 'signon_state'], 'SetSignonState/fallback')
    out.append(entry('SetSignonState', 'engine2', r))

    # 2 ProcessServerInfo — verify given, else derive
    print('== 2 ProcessServerInfo')
    given = '48 89 24 08 57 48 83 EC 30 48 FA 48 BA 02 00 00 00 FF 15'
    n, off = dn.rx_count(M['engine2'], given)
    print(f'  given n={n}')
    if n == 1:
        r = dict(needle=given, matches=1, status='ok')
    else:
        r = derive_anchors('engine2', ['ProcessServerInfo', 'ReceivedServerInfo', 'CSVCMsg_ServerInfo'], 'ProcessServerInfo')
    out.append(entry('ProcessServerInfo', 'engine2', r))

    # 3 ThinkReturn
    print('== 3 ThinkReturn')
    r = derive_anchors('client', ['CAM_Think', 'ThinkReturn', 'CAMThink', 'cam_think'], 'ThinkReturn')
    out.append(entry('ThinkReturn', 'client', r))

    # 4 TraceBullet (client) — anchors absent in client; server copy derived for reference
    print('== 4 TraceBullet')
    r = derive_anchors('client', ['TraceBullet', 'TracePlayer'], 'TraceBullet/client')
    srv = None
    sx = []
    for occ in [0x18179aa21, 0x18179aa59, 0x18179aa99, 0x181799a78]:
        lv, lit = lit_of('server', occ)
        sx += xrefs_exact('server', lv)
    if sx:
        srv = derive_insts(M['server'], sorted(set(sx)), 'TraceBullet/server')
    print(f'  server-fallback: {srv and (srv["status"], hex(srv.get("off") or 0))}')
    if not r and srv:
        globals()['SERVER_TRACEBULLET'] = srv
    out.append(entry('TraceBullet', 'client', r))

    # 5 MovementServices_CheckJumpButton
    print('== 5 CheckJumpButton')
    r = derive_anchors('client', ['jump_recently_pressed', 'jump_down_previous', 'jump_down',
                                  'CheckJumpButton', 'FL_WATERJUMP'], 'CJB/lit')
    if not r:
        for cv in ['sv_jump_spam_penalty_time', 'sv_jump_precision_enable', 'sv_jump_impulse',
                   'sv_legacy_jump', 'sv_staminajumpcost']:
            xs = convar_users('client', cv)
            if xs:
                r = derive_insts(M['client'], xs, f'CJB/convar:{cv}')
                if r: break
    out.append(entry('MovementServices_CheckJumpButton', 'client', r))

    # 6 SetDynamicAttributeValue_raw
    print('== 6 SetDynamicAttributeValue_raw')
    r = derive_anchors('client', ['SetDynamicAttributeValue', 'NetworkedDynamicAttributes'], 'SDAV')
    out.append(entry('SetDynamicAttributeValue_raw', 'client', r))

    # 7 ApplyMaterialVarsForBatch
    print('== 7 ApplyMaterialVarsForBatch')
    r = derive_anchors('materialsystem2', ['ApplyMaterialVarsForBatch', 'MaterialVars', 'ApplyMaterialVars'], 'AMVFB')
    out.append(entry('ApplyMaterialVarsForBatch', 'materialsystem2', r))

    # 8 SoundChannel
    print('== 8 SoundChannel')
    r = derive_anchors('soundsystem', ['SoundChannel', 'channel'], 'SoundChannel')
    out.append(entry('SoundChannel', 'soundsystem', r))

    # 9 GameSystem_Think_CheckSteamBan — verify old, else dual-string fn
    print('== 9 CheckSteamBan')
    old = '40 56 57 41 56 41 57 48 83 EC ? 48 8B 02'
    n, off = dn.rx_count(M['server'], old)
    print(f'  old n={n}')
    if n == 1:
        r = dict(needle=old, matches=1, status='ok')
    else:
        sv = M['server']; r = dict(needle=None, matches=0, status='failed')
        sx1 = []; sx2 = []
        for va, _ in occs('server', 'round_start'):
            lv, lit = lit_of('server', va); sx1 += xrefs_exact('server', lv)
        for va, _ in occs('server', 'round_end'):
            lv, lit = lit_of('server', va); sx2 += xrefs_exact('server', lv)
        st1 = set(); st2 = set()
        for x in sorted(set(sx1)):
            for c in dn.candidates(sv, x):
                if dn.valid_start(sv, c, x): st1.add(c); break
        for x in sorted(set(sx2)):
            for c in dn.candidates(sv, x):
                if dn.valid_start(sv, c, x): st2.add(c); break
        common = sorted(st1 & st2, reverse=True)
        print(f'  common fn starts {[hex(c) for c in common]}')
        iat = dn.iat_va(sv, 'SteamInternal_ContextInit')
        print(f'  IAT {hex(iat) if iat else None}')
        for s in common:
            for L in dn.LENGTHS:
                nd = dn.build_needle(sv, s, L)
                if not nd: continue
                n2, off2 = dn.rx_count(sv, nd)
                print(f'    cand {hex(s)} L={L} n={n2}')
                if n2 == 1:
                    r = dict(needle=nd, matches=1, status='ok'); break
            if r['status'] == 'ok': break
    out.append(entry('GameSystem_Think_CheckSteamBan', 'server', r))

    print(json.dumps(out, indent=1))
    stb = globals().get('SERVER_TRACEBULLET')
    if stb:
        print('SERVER_TRACEBULLET ' + stb['needle'])

if __name__ == '__main__':
    main()
