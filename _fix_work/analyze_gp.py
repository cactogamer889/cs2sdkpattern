import json, sys, time
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *

img, imagebase, sects, dd_rva, dd_size = load_pe()
text_s = sect(sects, '.text'); text_rva, text_vsize = text_s['va'], text_s['vsize']
text = img[text_rva:text_rva+text_vsize]
pdata = Pdata(img, dd_rva, dd_size)

needles = {
 "Update": "48 8B C4 89 50 ? 48 89 48 ? 55 53 56 57",
 "ValidateDirectChallengeCode": "4C 8B DC 48 83 EC 68 48 8D 05 ?? ?? ?? ?? 45 33 C9 49 89 43 E8",
 "get_inaccuracy": "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D ?? ?? ?? ?? 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 BA FF FF FF FF 45 33 C0",
 "UpdateSessionSettings": "48 89 5C 24 08 55 48 8B EC 48 83 EC 40 48 8D 05 ?? ?? ?? ?? 33 DB 48 89 45 F0 4C 8D 05 ?? ?? ?? ??",
 "GetMatchmakingStatusString": "40 53 48 83 EC ? 8B 15 ? ? ? ? 48 8B D9 65 48 8B 04 25 ? ? ? ? B9",
 "GP": "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D",
}

def fn_group(name, p):
    hits = scan_text(text, text_rva, p)
    groups = {}
    orphan = []
    for h in hits:
        f = pdata.fn_of(h)
        if not f:
            orphan.append(h); continue
        b, e = f
        groups.setdefault(b, dict(end=e, hits=[], size=e-b))
        groups[b]['hits'].append(h)
    return hits, groups, orphan

md = None
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
md = Cs(CS_ARCH_X86, CS_MODE_64)

def body(b, e, label, maxins=200):
    ins = list(md.disasm(img[b:e], b))
    print(f'--- {label} fn=0x{b:x}-0x{e:x} ({e-b}B, {len(ins)} ins)')
    n = 0
    for i in ins:
        m = rip_target(i)
        extra = f'  ; ->0x{m:x}' if m is not None else ''
        cs = cstr(img, m) if (m is not None and 0 <= m < len(img)) else None
        if cs is not None and cs.isprintable():
            extra += f' "{cs[:60]}"'
        print(f'  0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')
        n += 1
        if n >= maxins:
            print('  ...truncated'); break

# ---- GP group: full bodies of all25
hits, groups, orphan = fn_group('GP', needles['GP'])
print(f'GP: {len(hits)} hits -> {len(groups)} distinct fns, orphan={len(orphan)}')
# byte-identical grouping
import hashlib
sig = {}
for b, g in sorted(groups.items()):
    h = hashlib.sha1(img[b:g['end']]).hexdigest()[:8]
    sig.setdefault(h, []).append(b)
print('byte-identical body groups:')
for h, bs in sig.items():
    print(f'  {h}: {len(bs)} fns {[hex(x) for x in bs]}')

for b in sorted(groups):
    g = groups[b]
    body(b, g['end'], f'GP cand hit0x{g["hits"][0]:x}', maxins=60)

json.dump({k: sorted(v) for k, v in sig.items()}, open(r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work\gp_groups.json','w'), indent=1)
