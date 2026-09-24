import sys, os, re, json, bisect
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

img, imagebase, sects, dd_rva, dd_size = load_pe()
text_s = sect(sects, '.text'); text_rva, text_vsize = text_s['va'], text_s['vsize']
text = img[text_rva:text_rva + text_vsize]
pdata = Pdata(img, dd_rva, dd_size)
md = Cs(CS_ARCH_X86, CS_MODE_64)
md.detail = True
PREFIX = {0xF0, 0xF2, 0xF3, 0x2E, 0x36, 0x3E, 0x26, 0x64, 0x65, 0x66, 0x67}

def split_insns(b, e):
    out = []
    for ins in md.disasm(img[b:e], b, count=0):
        out.append((ins.address, bytes(ins.bytes), ins.mnemonic))
        if ins.address + ins.size >= e: break
    return out

def mask_ranges(bs, concrete_branch):
    m = set()
    i = 0; n = len(bs)
    while i < n and (bs[i] in PREFIX or 0x40 <= bs[i] <= 0x4F):
        i += 1
    if i < n:
        op = bs[i]
        if op == 0x0F:
            i += 3 if (i + 1 < n and bs[i + 1] in (0x38, 0x3A)) else 2
        else:
            i += 1
        if i < n and (bs[i] & 0xC7) == 0x05 and (bs[i] & 0xC0) == 0x00:
            for k in range(4): m.add(i + 1 + k)
    if not concrete_branch:
        if bs[0] in (0xE8, 0xE9) and n >= 5:
            for k in range(1, 5): m.add(k)
        elif bs[0] == 0x0F and n >= 6 and 0x80 <= bs[1] <= 0x8F:
            for k in range(2, 6): m.add(k)
    return m

def build_needle(target, concrete_branch=False, cap=130):
    f = pdata.fn_of(target)
    if not f or f[0] != target:
        return None, None, 'not-pdata-begin'
    e = f[1]
    k = bisect.bisect_left(pdata.begins, e)
    while k < len(pdata.ents) and pdata.ents[k][0] == e:
        e = pdata.ents[k][1]; k += 1
    tokens = []
    for addr, bs, mnem in split_insns(target, e):
        mr = mask_ranges(bs, concrete_branch)
        for j, byte in enumerate(bs):
            tokens.append('??' if j in mr else f'{byte:02X}')
        if len(tokens) >= 8:
            hits = scan_text(text, text_rva, ' '.join(tokens))
            if len(hits) == 1:
                return ' '.join(tokens), hits[0], 'ok'
        if len(tokens) > cap:
            break
    return ' '.join(tokens), None, 'ambiguous'

print('== get_inaccuracy body field check (0x80c310)')
FIELDS = {0x750, 0x758, 0x760, 0x768, 0x770, 0x778, 0x780, 0x788, 0x7B8, 0x7BC, 0x7C0, 0x7E0, 0x7E4, 0x1A18, 0x1A20, 0x1A28}
f = pdata.fn_of(0x80c310)
for i in md.disasm(img[0x80c310:f[1]], 0x80c310):
    for op in i.operands:
        if op.type == 3 and hasattr(op.mem, 'disp'):
            d = op.mem.disp & 0xFFFFFFFF
            if d in FIELDS or (0x1900 <= d <= 0x1B00):
                print(f'   0x{i.address:x}: {i.mnemonic} {i.op_str}  ; field {d:#x}')

nd, hit, st = build_needle(0x80c310, concrete_branch=False)
used = 'masked-branches'
if st != 'ok':
    nd, hit, st = build_needle(0x80c310, concrete_branch=True)
    used = 'concrete-branches'
print(f'get_inaccuracy: {st} hit={hex(hit) if hit else None} via={used}')
ok_gi = (st == 'ok' and hit == 0x80c310)

needles = json.load(open(r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work\needles.json'))
needles['get_inaccuracy'] = [nd, hex(hit) if hit else None, st, used]

NOTES = {
 "IsPlayerConnected": "Registered fn: dispatch fn 0xfcc0b0 block {lea rax,0xfc9d70; lea rcx,\"IsPlayerConnected\"; lea r8,desc; call0xf49d60}; null-controller guard + tail getter.",
 "IsPlayerAlive": "Same dispatch fn block {lea rax,0xfc9cd0; lea rcx,\"IsPlayerAlive\"}; bool life/team state logic.",
 "GetPlayerPing": "Dispatch fn block {lea rax,0xfa95c0; lea rcx,\"GetPlayerPing\"; call0xf47040}; thin wrapper -> m_iPing getter.",
 "GetPlayerKills": "Dispatch fn block {lea rax,0xfa8ea0; lea rcx,\"GetPlayerKills\"}; loads CCSPlayerControllerServices[0x828] -> tail getter.",
 "GetPlayerRoundKills": "Dispatch fn block {lea rax,0xfa9850; lea rcx,\"GetPlayerRoundKills\"}; ActionTrackingServices tail getter.",
 "GetPlayerAssists": "Dispatch fn block {lea rax,0xfa7aa0; lea rcx,\"GetPlayerAssists\"}; ActionTrackingServices tail getter.",
 "GetPlayerDeaths": "Dispatch fn block {lea rax,0xfa8d10; lea rcx,\"GetPlayerDeaths\"}; ActionTrackingServices tail getter.",
 "GetPlayerMVPs": "Dispatch fn block {lea rax,0xfa9010; lea rcx,\"GetPlayerMVPs\"}; tail getter (m_iMVPs).",
 "GetMatchmakingStatusString": "Dispatch fn block {lea rax,0xfa4da0; lea rcx,\"GetMatchmakingStatusString\"}; body formats status int global into static buffer, returns string.",
 "UpdateSessionSettings": "Matchmaking-session package registration {lea rax,0xff8260; lea rcx,\"UpdateSessionSettings\"; desc:\"Updates current matchmaking sesesion with given values.\"}; body applies settings to game/mmqueue session. (Alt KV-string variant 0x10b79e0 registered in friends/party package, not this pattern's DB family.)",
 "ValidateDirectChallengeCode": "Direct-challenge package registration {lea rax,0xff8e90; lea rcx,\"ValidateDirectChallengeCode\"}; body parses/validates challenge code string.",
 "Update": "Source2ClientPrediction001 vtable slot11 == CPrediction vtable slot11 == 0xbf1e40; body contains assertion tags \"CPrediction::Update\" + \"prediction.cpp\" line 0xa44; uses (this, int reason).",
 "get_inaccuracy": "Weapon virtual slot 0xCF8 (index 415) impl 0x80c310 shared by 38 weapon classes (base C_CSWeaponBase); unique call sites patterns.hpp base_fire_guns_get_inaccuracy / _alt call [vtable+0xCF8] with (this,0,0), float return; distinct from get_spread (0x486391001A0000... array reader).",
}

print('\n== FINAL VERIFY all13')
results = {}
allok = True
for nm, (needle, rva_s, st, used) in needles.items():
    if nm != 'get_inaccuracy' or True:
        pass
    rva = int(rva_s, 16)
    hits = scan_text(text, text_rva, needle)
    pb = pdata.fn_of(rva)
    tok = needle.split()
    fmt_ok = all(t == '??' or (len(t) == 2 and all(c in '0123456789ABCDEF' for c in t)) for t in tok)
    ok = (len(hits) == 1 and hits[0] == rva and pb is not None and pb[0] == rva and fmt_ok and st == 'ok')
    if nm == 'get_inaccuracy' and not ok_gi: ok = False
    allok = allok and ok
    results[nm] = {"needle": needle, "rva": f"0x{rva:x}", "status": "ok" if ok else "blocked",
                   "note": NOTES[nm] + f" Verify: .text scan n={len(hits)}, hit=0x{hits[0]:x}==rva, rva=pdata BeginAddress, via={used}."}
    print(f'{nm:30s} n={len(hits)} hit={hex(hits[0])} rva={rva_s} begin={pb[0]==rva} fmt={fmt_ok} -> {"ok" if ok else "BLOCKED"}')
print('ALL OK' if allok else 'SOME BLOCKED')

# client.dll path actually loaded
pe_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pe_lib.py')).read()
m = re.findall(r"['\"]([^'\"]*client\.dll)['\"]", pe_src, re.I)
client_path = os.path.realpath(m[0]) if m else ''
if not os.path.exists(client_path):
    cands = []
    for root, dirs, files in os.walk(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))):
        if 'client.dll' in files and 'win64' in root.replace('/', '\\'):
            cands.append(os.path.join(root, 'client.dll'))
    client_path = cands[0] if cands else client_path
print('client_dll_path_used =', client_path, os.path.exists(client_path))

json.dump({"client_dll_path_used": client_path, "results": results},
          open(r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_multi.json', 'w'), indent=2)
json.dump(needles, open(r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work\needles.json', 'w'), indent=1)
print('wrote _fix_multi.json; count=', len(results))
