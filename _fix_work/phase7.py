import sys, struct, json, collections, bisect
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

img, imagebase, sects, dd_rva, dd_size = load_pe()
text_s = sect(sects, '.text'); text_rva, text_vsize = text_s['va'], text_s['vsize']
text = img[text_rva:text_rva + text_vsize]
pdata = Pdata(img, dd_rva, dd_size)
md = Cs(CS_ARCH_X86, CS_MODE_64)
PREFIX = {0xF0, 0xF2, 0xF3, 0x2E, 0x36, 0x3E, 0x26, 0x64, 0x65, 0x66, 0x67}

def split_insns(b, e):
    out = []
    i = b
    for ins in md.disasm(img[i:e], i, count=0):
        out.append((ins.address, bytes(ins.bytes), ins.mnemonic))
        i = ins.address + ins.size
        if i >= e: break
    return out

def mask_ranges(addr, bs, mnem, concrete_branch):
    """return set of byte-offsets (within insn) to mask"""
    m = set()
    # rip-rel disp
    i = 0
    n = len(bs)
    while i < n and (bs[i] in PREFIX or 0x40 <= bs[i] <= 0x4F):
        i += 1
    if i < n:
        op = bs[i]
        if op == 0x0F:
            if i + 1 < n and bs[i + 1] in (0x38, 0x3A):
                i += 3
            else:
                i += 2
        else:
            i += 1
        if i < n:
            modrm = bs[i]
            if (modrm & 0xC7) == 0x05:  # mod=00 rm=101 -> rip-rel (or mod!=00? b&0xC7 masks mod bits: mod=00 check needs &0xC0==0)
                if (modrm & 0xC0) == 0x00:
                    for k in range(4):
                        m.add(i + 1 + k)
    # branch rel32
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
    # include split continuation
    e = f[1]
    k = bisect.bisect_left(pdata.begins, e)
    while k < len(pdata.ents) and pdata.ents[k][0] == e:
        e = pdata.ents[k][1]; k += 1
    insns = split_insns(target, e)
    tokens = []
    for idx, (addr, bs, mnem) in enumerate(insns):
        mr = mask_ranges(addr, bs, mnem, concrete_branch)
        for j, byte in enumerate(bs):
            tokens.append('??' if j in mr else f'{byte:02X}')
        if len(tokens) >= 8:
            needle = ' '.join(tokens)
            hits = scan_text(text, text_rva, needle)
            if len(hits) == 1:
                return needle, hits[0], 'ok'
        if len(tokens) > cap:
            break
    return ' '.join(tokens), None, 'ambiguous'

vt = json.load(open(r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\target\release\include\interfaces\vtables.json'))
cd = vt['modules']['client.dll']

print('==== step1: callsite context + weapon slot18/19')
for h in [0x804007, 0x80af8b]:
    for i in list(md.disasm(img[h - 0x40:h + 0x30], h - 0x40)):
        extra = ''
        m = rip_target(i)
        if m is not None and 0 <= m < len(img):
            extra = f' ; ->0x{m:x}'
        mark = '  <<<' if i.address == h else ''
        print(f'  0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}{mark}')
    print('  ----')

weap = {}
for n, c in cd.items():
    if n.startswith(('C_AK47', 'C_DEagle', 'C_Weapon', 'C_C4', 'C_Taser')) or 'CSWeapon' in n:
        ms = {m['index']: m['rva'] for m in c.get('methods', [])}
        if ms: weap[n] = ms
for slot in (415, 416, 414, 413):
    cnt = collections.Counter(ms.get(slot) for ms in weap.values() if ms.get(slot) is not None)
    print(f'  weapon slot{slot}: {[(hex(r) if r else None, n) for r, n in cnt.most_common(6)]} missing={sum(1 for ms in weap.values() if ms.get(slot) is None)}')

def body_of(r, label, maxins=70):
    f = pdata.fn_of(r)
    print(f'  ## {label} {r:#x} pdata={f} ({f[1]-f[0] if f else "?"}B)')
    if not f: return
    for i in list(md.disasm(img[r:f[1]], r))[:maxins]:
        extra = ''
        m = rip_target(i)
        if m is not None and 0 <= m < len(img):
            extra = f' ; ->0x{m:x}'
            st = cstr(img, m, 60)
            if st and st.isprintable() and len(st) >= 4: extra += f' "{st[:50]}"'
        print(f'    0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')

s18 = collections.Counter(ms.get(415) for ms in weap.values() if ms.get(415) is not None).most_common(1)[0][0]
s19 = collections.Counter(ms.get(416) for ms in weap.values() if ms.get(416) is not None).most_common(1)[0][0]
body_of(s18, 'weapon slot415 = get_inaccuracy?')
body_of(s19, 'weapon slot416')

print('\n==== step2: build needles for12 known targets')
targets = {
    "IsPlayerConnected": 0xfc9d70,
    "IsPlayerAlive": 0xfc9cd0,
    "GetPlayerPing": 0xfa95c0,
    "GetPlayerKills": 0xfa8ea0,
    "GetPlayerRoundKills": 0xfa9850,
    "GetPlayerAssists": 0xfa7aa0,
    "GetPlayerDeaths": 0xfa8d10,
    "GetPlayerMVPs": 0xfa9010,
    "GetMatchmakingStatusString": 0xfa4da0,
    "UpdateSessionSettings": 0xff8260,
    "ValidateDirectChallengeCode": 0xff8e90,
    "Update": 0xbf1e40,
}
res = {}
for nm, t in targets.items():
    nd, hit, st = build_needle(t, concrete_branch=False)
    used = 'masked-branches'
    if st != 'ok':
        nd, hit, st2 = build_needle(t, concrete_branch=True)
        if st2 == 'ok':
            st = st2; used = 'concrete-branches'
    ok = (st == 'ok' and hit == t and pdata.fn_of(hit) and pdata.fn_of(hit)[0] == hit)
    res[nm] = (nd, hit, st, used)
    print(f'{nm:30s} {st:10s} hit={hex(hit) if hit else None} target={hex(t)} via={used} MATCH={ok}')
    if nd and (st != 'ok' or hit != t):
        print(f'   needle={nd[:200]}')

json.dump({k: [v[0], hex(v[1]) if v[1] else None, v[2], v[3]] for k, v in res.items()},
          open(r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work\needles.json', 'w'), indent=1)
print('saved needles.json')
