import sys, struct, json
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *

img, imagebase, sects, dd_rva, dd_size = load_pe()
text_s = sect(sects, '.text'); text_rva, text_vsize = text_s['va'], text_s['vsize']
text = img[text_rva:text_rva + text_vsize]
rdata = sect(sects, '.rdata'); rd_rva, rd_vsize = rdata['va'], rdata['vsize']
pdata = Pdata(img, dd_rva, dd_size)

targets = {
 "IsPlayerConnected": 0x1ceb928,
 "IsPlayerAlive": 0x1ceb940,
 "GetPlayerPing": 0x1ceb950,
 "GetPlayerKills": 0x1ceb960,
 "GetPlayerRoundKills": 0x1ceb970,
 "GetPlayerAssists": 0x1ceb988,
 "GetPlayerDeaths": 0x1ceb9a0,
 "GetPlayerMVPs": 0x1ceb9b0,
 "GetMatchmakingStatusString": 0x1cf0ab8,
 "UpdateSessionSettings": 0x1cf05c8,
 "ValidateDirectChallengeCode": 0x1ce85d8,
 "desc_GMSS": 0x1cf0a40,   # "'Finding Match', 'Staring Match' etc." desc string
 "desc_USS": 0x1cf0550 + 0, # near USS
 "GetPlayerMoney": None,
}
# find exact rvas for extra strings
for s in ["GetPlayerMoney", "IsSessionActive", "'Finding Match'"]:
    b = s.encode()
    i = img.find(b)
    if i >= 0:
        targets[f'x_{s[:20]}'] = i
        print(f'found {s!r} @ {i:#x}')

from capstone import Cs, CS_ARCH_X86, CS_MODE_64
md = Cs(CS_ARCH_X86, CS_MODE_64)

for n, r in targets.items():
    if r is None: continue
    hits = str_xrefs(text, text_rva, r)
    print(f'\n== {n} str@{r:#x} xrefs(end-addr) = {[hex(h) for h in hits[:10]]} (n={len(hits)})')
    for h in hits[:6]:
        # disasm a window ending at h to show the LEA and surroundings
        b = max(text_rva, h - 40)
        code = img[b:h + 60]
        f = pdata.fn_of(h)
        fninfo = f'containing_fn=0x{f[0]:x}-0x{f[1]:x}' if f else 'no-fn'
        print(f'  --- xref ends at {h:#x} ({fninfo})')
        insns = list(md.disasm(code, b))
        for i in insns:
            mark = '  <<<' if i.address + i.size == h else ''
            m = rip_target(i)
            extra = ''
            if m is not None and 0 <= m < len(img):
                extra = f' ; ->0x{m:x}'
                st = cstr(img, m, 80)
                if st and st.isprintable():
                    extra += f' "{st[:60]}"'
            print(f'    0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}{mark}')
