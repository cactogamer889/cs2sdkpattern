#!/usr/bin/env python3
# RAW-FILE CS2 pattern needle derivation: PE parse -> string scan -> RIP-rel xref
# -> prologue extraction -> wildcard mask -> n==1 whole-file verify.
import struct, re, sys, json, time
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

GAME = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game"
MODS = {
    'engine2':        GAME + r"\bin\win64\engine2.dll",
    'client':         GAME + r"\csgo\bin\win64\client.dll",
    'materialsystem2':GAME + r"\bin\win64\materialsystem2.dll",
    'soundsystem':    GAME + r"\bin\win64\soundsystem.dll",
    'server':         GAME + r"\csgo\bin\win64\server.dll",
}
MD = Cs(CS_ARCH_X86, CS_MODE_64); MD.detail = True
LENGTHS = [40, 48, 32, 56, 64, 24, 72, 80, 96]
RIPRX = re.compile(rb'(?=[\x40-\x4F]?(?:\x89|\x8B|\x8D)[\x05\x0D\x15\x1D\x25\x2D\x35\x3D]....)', re.S)
PREFIXES = {0xF0, 0xF2, 0xF3, 0x2E, 0x36, 0x3E, 0x26, 0x64, 0x65, 0x66, 0x67}
FIRSTB = set(range(0x40, 0x50)) | {0xF3, 0xF2, 0x50, 0x51, 0x52, 0x53, 0x54, 0x55, 0x56, 0x57, 0x6A, 0x66}

def log(*a):
    print(*a, file=sys.stderr, flush=True)

def load(path):
    d = open(path, 'rb').read()
    e = struct.unpack_from('<I', d, 0x3C)[0]
    coff = e + 4
    nsec = struct.unpack_from('<H', d, coff + 6)[0]
    optsz = struct.unpack_from('<H', d, coff + 20)[0]
    opt = coff + 20
    assert struct.unpack_from('<H', d, opt)[0] == 0x20B, 'not PE32+'
    base = struct.unpack_from('<Q', d, opt + 24)[0]
    secs = []
    for i in range(nsec):
        o = opt + optsz + i * 40
        name = d[o:o + 8].rstrip(b'\0').decode('latin1')
        vsize, va, rawsz, rawptr = struct.unpack_from('<IIII', d, o + 8)
        secs.append(dict(name=name, va=va, vsize=vsize, rawptr=rawptr, rawsz=rawsz,
                         exec=bool(struct.unpack_from('<I', d, o + 36)[0] & 0x20000000)))
    return dict(data=d, base=base, secs=secs, opt=opt, path=path)

def off2va(m, off):
    for s in m['secs']:
        if s['rawptr'] <= off < s['rawptr'] + s['rawsz']:
            return m['base'] + s['va'] + (off - s['rawptr']), s
    return None, None

def va2off(m, va):
    rva = va - m['base']
    for s in m['secs']:
        if s['va'] <= rva < s['va'] + max(s['vsize'], s['rawsz']):
            r = rva - s['va']
            if r < s['rawsz']:
                return s['rawptr'] + r
    return None

def cstr(m, off):
    d = m['data']; e = d.find(b'\0', off)
    return d[off:e].decode('latin1', 'replace')

def string_vas(m, s, cap=40):
    b = s.encode(); d = m['data']; out = []; i = d.find(b)
    while i != -1 and len(out) < cap:
        va, sec = off2va(m, i)
        if va is not None:
            out.append((va, sec['name']))
        i = d.find(b, i + 1)
    return out

def scan_xrefs(m, want):
    """want: set of target VAs -> {va: [inst_file_off]}"""
    out = {v: [] for v in want}
    if not want: return out
    d = m['data']
    for s in m['secs']:
        if not s['exec']: continue
        seg = d[s['rawptr']:s['rawptr'] + s['rawsz']]
        base_va = m['base'] + s['va']
        for mt in RIPRX.finditer(seg):
            p = mt.start()
            if 0x40 <= seg[p] <= 0x4F:
                if p + 7 > len(seg): continue
                if (seg[p + 2] & 0xC7) != 0x05: continue
                ilen, disp = 7, struct.unpack_from('<i', seg, p + 3)[0]
            else:
                if p + 6 > len(seg): continue
                if (seg[p + 1] & 0xC7) != 0x05: continue
                ilen, disp = 6, struct.unpack_from('<i', seg, p + 2)[0]
            tgt = base_va + p + ilen + disp
            if tgt in out:
                out[tgt].append(s['rawptr'] + p)
    return out

def candidates(m, xref, back=0x3000):
    d = m['data']; lo = max(0, xref - back); c = set()
    j = d.find(b'\xF3\x0F\x1E\xFA', lo, xref)
    while j != -1:
        c.add(j); j = d.find(b'\xF3\x0F\x1E\xFA', j + 1, xref)
    for o in range(lo + 2, xref):
        if d[o] != 0xCC and d[o - 1] == 0xCC and d[o - 2] == 0xCC:
            c.add(o)
    # 16-byte aligned prologue-looking starts
    lo_va, _ = off2va(m, lo)
    if lo_va is not None:
        start_va = (lo_va + 15) & ~15
        o = va2off(m, start_va)
        while o is not None and o < xref:
            if d[o] in FIRSTB: c.add(o)
            o += 16
            if o >= len(d): break
    return sorted(c, reverse=True)

def valid_start(m, o, xref, maxins=6000):
    d = m['data']
    if o >= xref: return False
    code = d[o:xref + 16]
    n = 0
    for ins in MD.disasm(code, o):
        n += 1
        if ins.address == xref: return True
        if ins.address > xref: return False
        if n > maxins: return False
    return False

def build_needle(m, start, length=40):
    d = m['data']
    code = d[start:start + length + 64]
    toks = []; end = start + length; done = False
    for ins in MD.disasm(code, start):
        if ins.address >= end and toks:
            done = True; break
        bs = list(ins.bytes); n = len(bs)
        mask = set()
        i = 0
        while i < n and (bs[i] in PREFIXES or 0x40 <= bs[i] <= 0x4F):
            i += 1
        op = bs[i] if i < n else None
        op2 = bs[i + 1] if i + 1 < n else None
        rip = 'rip]' in ins.op_str
        if op in (0x80, 0x83, 0xC6, 0x6A):
            imm = 1
            if op in (0x80, 0x83, 0xC6): mask.update(range(n - imm, n))
        if op in (0x81, 0xC7, 0x68):
            imm = 4; mask.update(range(n - imm, n))
        if op in (0xE8, 0xE9):
            mask.update(range(n - 4, n))
        if op == 0x0F and op2 is not None and 0x80 <= op2 <= 0x8F:
            mask.update(range(n - 4, n))
        if rip:
            if op in (0xC6, 0xC7):
                isz = 1 if op == 0xC6 else 4
                mask.update(range(n - 4 - isz, n - isz))
            else:
                mask.update(range(n - 4, n))
        for k in range(n):
            toks.append('?' if k in mask else '%02X' % bs[k])
        if done: break
    if not done:
        return None
    return ' '.join(toks)

def rx_count(m, needle):
    parts = []
    for t in needle.split():
        parts.append(b'.' if t == '?' else re.escape(bytes.fromhex(t)))
    rx = re.compile(b''.join(parts), re.S)
    it = rx.finditer(m['data'])
    first = None; n = 0
    for mt in it:
        if n == 0: first = mt.start()
        n += 1
        if n > 50: break
    return n, first

def derive(m, anchors, cap=40, maxval=600):
    want = {}; 
    for a in anchors:
        vs = string_vas(m, a, cap)
        want[a] = vs
        log(f'    anchor "{a}": {len(vs)} occ', [f'{hex(v)}/{sec}' for v, sec in vs[:6]])
        if len(vs) > 6: log(f'      ...')
    allva = set()
    for vs in want.values():
        allva.update(v for v, _ in vs)
    xrefs = scan_xrefs(m, allva)
    tried = 0; best = None
    for a in anchors:
        for va, _sec in want[a]:
            xs = xrefs.get(va, [])
            if not xs: continue
            log(f'    xrefs to "{a}" @{hex(va)}: {[hex(x) for x in xs[:8]]}')
            for x in xs[:25]:
                for cand in candidates(m, x):
                    tried += 1
                    if tried > maxval: break
                    if not valid_start(m, cand, x): continue
                    for L in LENGTHS:
                        nd = build_needle(m, cand, L)
                        if not nd: continue
                        n, off = rx_count(m, nd)
                        if best is None: best = (nd, n, a)
                        log(f'      cand {hex(cand)} L={L} n={n}')
                        if n == 1:
                            rva = off2va(m, off)[0] - m['base']
                            log(f'      OK n=1 off={hex(off)} rva={hex(rva)} anchor={a}')
                            return dict(needle=nd, matches=1, status='ok', anchor=a, off=off)
                if tried > maxval: break
            if tried > maxval: break
        if tried > maxval: break
    if best:
        return dict(needle=best[0], matches=best[1], status='failed', anchor=best[2], off=None)
    return dict(needle=None, matches=0, status='failed', anchor=None, off=None)

def iat_va(m, sym):
    d = m['data']
    rva, sz = struct.unpack_from('<II', d, m['opt'] + 112 + 8)
    if not rva: return None
    off = va2off(m, m['base'] + rva)
    if off is None: return None
    while True:
        oft, _ts, _fc, nrva, ft = struct.unpack_from('<IIIII', d, off)
        if oft == 0 and nrva == 0: break
        no = va2off(m, m['base'] + nrva)
        t = va2off(m, m['base'] + (oft or ft))
        idx = 0
        while t is not None and idx < 4000:
            e = struct.unpack_from('<Q', d, t + idx * 8)[0]
            if e == 0: break
            if not (e >> 63):
                nm = cstr(m, va2off(m, m['base'] + e) + 2)
                if nm == sym:
                    return m['base'] + ft + idx * 8
            idx += 1
        off += 20
    return None

def result(name, module, r):
    return dict(name=name, module=module, new_needle=r['needle'] or '',
                matches=r['matches'], status=r['status'])

def main():
    t0 = time.time()
    M = {k: load(p) for k, p in MODS.items()}
    for k, m in M.items():
        log(f'{k}: imagebase={hex(m["base"])} size={len(m["data"])} text={[s["name"] for s in m["secs"] if s["exec"]]}')
    out = []

    # 1 SetSignonState
    log('== SetSignonState (engine2)')
    r = derive(M['engine2'], ['SetSignonState', 'signon_state', 'CHLTVClient'])
    out.append(result('SetSignonState', 'engine2', r))

    # 2 ProcessServerInfo — verify given CNetwork needle first
    log('== ProcessServerInfo (engine2)')
    given = '48 89 24 08 57 48 83 EC 30 48 FA 48 BA 02 00 00 00 FF 15'
    n, off = rx_count(M['engine2'], given)
    log(f'    given CNetwork needle: n={n} off={hex(off) if off is not None else None}'
        + (f' rva={hex(off2va(M["engine2"], off)[0] - M["engine2"]["base"])}' if off is not None else '')
        + ' (expect 0x6A250)')
    if n == 1:
        r = dict(needle=given, matches=1, status='ok')
    else:
        r = derive(M['engine2'], ['ProcessServerInfo', 'ReceivedServerInfo', 'CSVCMsg_ServerInfo'])
    out.append(result('ProcessServerInfo', 'engine2', r))

    # 3 ThinkReturn
    log('== ThinkReturn (client)')
    r = derive(M['client'], ['CAM_Think', 'ThinkReturn'])
    out.append(result('ThinkReturn', 'client', r))

    # 4 TraceBullet
    log('== TraceBullet (client)')
    r = derive(M['client'], ['TraceBullet'])
    out.append(result('TraceBullet', 'client', r))

    # 5 MovementServices_CheckJumpButton
    log('== MovementServices_CheckJumpButton (client)')
    r = derive(M['client'], ['CheckJumpButton', 'FL_WATERJUMP', 'WaterJump'])
    out.append(result('MovementServices_CheckJumpButton', 'client', r))

    # 6 SetDynamicAttributeValue_raw
    log('== SetDynamicAttributeValue_raw (client)')
    r = derive(M['client'], ['SetDynamicAttributeValue', 'NetworkedDynamicAttributes'])
    out.append(result('SetDynamicAttributeValue_raw', 'client', r))

    # 7 ApplyMaterialVarsForBatch
    log('== ApplyMaterialVarsForBatch (materialsystem2)')
    r = derive(M['materialsystem2'], ['ApplyMaterialVarsForBatch', 'MaterialVars'])
    out.append(result('ApplyMaterialVarsForBatch', 'materialsystem2', r))

    # 8 SoundChannel (soundsystem)
    log('== SoundChannel (soundsystem)')
    r = derive(M['soundsystem'], ['SoundChannel', 'channel'])
    out.append(result('SoundChannel', 'soundsystem', r))

    # 9 GameSystem_Think_CheckSteamBan — verify old needle first
    log('== GameSystem_Think_CheckSteamBan (server)')
    old = '40 56 57 41 56 41 57 48 83 EC ? 48 8B 02'
    n, off = rx_count(M['server'], old)
    log(f'    old needle: n={n} off={hex(off) if off is not None else None}'
        + (f' rva={hex(off2va(M["server"], off)[0] - M["server"]["base"])}' if off is not None else ''))
    if n == 1:
        r = dict(needle=old, matches=1, status='ok')
    else:
        # functions xrefing BOTH round_start AND round_end (+ SteamInternal_ContextInit IAT)
        sv = M['server']
        v1 = string_vas(sv, 'round_start'); v2 = string_vas(sv, 'round_end')
        log(f'    round_start {[hex(v) for v,_ in v1]} round_end {[hex(v) for v,_ in v2]}')
        x1 = scan_xrefs(sv, {v for v, _ in v1}); x2 = scan_xrefs(sv, {v for v, _ in v2})
        starts1 = set(); starts2 = set()
        for v, _ in v1:
            for x in x1.get(v, []):
                for c in candidates(sv, x):
                    if valid_start(sv, c, x): starts1.add(c); break
        for v, _ in v2:
            for x in x2.get(v, []):
                for c in candidates(sv, x):
                    if valid_start(sv, c, x): starts2.add(c); break
        common = sorted(starts1 & starts2, reverse=True)
        log(f'    common fn starts: {[hex(c) for c in common]}')
        iat = iat_va(sv, 'SteamInternal_ContextInit')
        log(f'    IAT SteamInternal_ContextInit = {hex(iat) if iat else None}')
        r = dict(needle=None, matches=0, status='failed')
        for s in common:
            for L in LENGTHS:
                nd = build_needle(sv, s, L)
                if not nd: continue
                n2, off2 = rx_count(sv, nd)
                log(f'    cand {hex(s)} L={L} n={n2}')
                if n2 == 1:
                    r = dict(needle=nd, matches=1, status='ok')
                    break
            if r['status'] == 'ok': break
    out.append(result('GameSystem_Think_CheckSteamBan', 'server', r))

    print(json.dumps(out, indent=1))
    log(f'total {time.time()-t0:.1f}s')

if __name__ == '__main__':
    main()
