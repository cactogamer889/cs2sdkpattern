import sys, struct, json
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *

img, imagebase, sects, dd_rva, dd_size = load_pe()
text_s = sect(sects, '.text'); text_rva, text_vsize = text_s['va'], text_s['vsize']
rdata = sect(sects, '.rdata'); rd_rva, rd_vsize = rdata['va'], rdata['vsize']
pdata = Pdata(img, dd_rva, dd_size)

names = {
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
}
for n, r in names.items():
    print(f'check {n}: @{r:#x} = {cstr(img, r)!r}')

def find_ptrs(target_rva):
    needle = struct.pack('<Q', imagebase + target_rva)
    out = []
    start = 0
    while True:
        i = img.find(needle, start)
        if i < 0: break
        out.append(i)
        start = i + 1
    return out

def is_fn(rva):
    f = pdata.fn_of(rva)
    return f is not None and f[0] == rva

def classify(q):
    if imagebase <= q < imagebase + len(img):
        rr = q - imagebase
        if is_fn(rr):
            return f'FN 0x{rr:x}'
        if text_rva <= rr < text_rva + text_vsize:
            return f'text(non-fn) 0x{rr:x}'
        if rd_rva <= rr < rd_rva + rd_vsize:
            ss = cstr(img, rr, 100)
            if ss is not None and ss.isprintable() and len(ss) >= 4:
                return f'str "{ss[:70]}"'
            return f'rdata 0x{rr:x}'
        return f'img 0x{rr:x}'
    return ''

result = {}
for n, r in names.items():
    ptrs = find_ptrs(r)
    print(f'\n== {n} str@{r:#x} ptrrefs={[hex(p) for p in ptrs]}')
    for p in ptrs:
        print(f'  around descriptor @{p:#x}:')
        fns = []
        for off in range(p - 80, p + 112, 8):
            q = struct.unpack_from('<Q', img, off)[0]
            note = classify(q)
            mk = '<<<' if off == p else '   '
            if note or off == p:
                print(f'   {mk} [{off - p:+4d}] {q:#018x} {note}')
            if note.startswith('FN '):
                fns.append((off - p, int(note.split()[1], 16)))
        result.setdefault(n, []).append((p, fns))

print('\n=== SUMMARY ===')
for n, entries in result.items():
    for p, fns in entries:
        print(f'{n:30s} @{p:#x} fns={[(d, hex(r)) for d, r in fns]}')
json.dump({n: [[p, [[d, r] for d, r in fns]] for p, fns in e] for n, e in result.items()},
          open(r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work\desc.json', 'w'), indent=1)

# wide window dumps for two representative pools
for label, start in [('GP-pool', 0x1ceb8e0), ('GMSS-pool', 0x1cf0a40), ('USS-pool', 0x1cf0550), ('VDCC-pool', 0x1ce8560)]:
    lo = start; hi = start + 260
    raw = bytes(c if 32 <= c < 127 else (10 if c == 0 else 46) for c in img[lo:hi])
    print(f'\n--- {label} @{lo:#x} ---')
    print(raw.decode())
