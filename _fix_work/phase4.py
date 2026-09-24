import sys, struct, json, collections
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

img, imagebase, sects, dd_rva, dd_size = load_pe()
text_s = sect(sects, '.text'); text_rva, text_vsize = text_s['va'], text_s['vsize']
text = img[text_rva:text_rva + text_vsize]
pdata = Pdata(img, dd_rva, dd_size)
md = Cs(CS_ARCH_X86, CS_MODE_64)

def classify_q(q):
    if imagebase <= q < imagebase + len(img):
        rr = q - imagebase
        f = pdata.fn_of(rr)
        if f and f[0] == rr:
            return f'FN 0x{rr:x}'
        st = cstr(img, rr, 120) if rr < len(img) else None
        if st and st.isprintable() and len(st) >= 4:
            return f'str "{st[:90]}"'
        return f'ptr 0x{rr:x}'
    if 0x10000 <= q < 0x100000000:
        return f'u32ish {q:#x}'
    return ''

print('#### Update c1 va-ref neighborhoods')
for p in [0x1b25410, 0x1c33088]:
    print(f'-- @{p:#x}')
    for off in range(p - 0x40, p + 0x50, 8):
        q = struct.unpack_from('<Q', img, off)[0]
        note = classify_q(q)
        mk = '<<<' if off == p else '    '
        if note or off == p:
            print(f'   {mk} [{off - p:+5d}] {q:#018x} {note}')

print('\n#### Update c2 va-ref neighborhood')
p = 0x1c6ba28
for off in range(p - 0x60, p + 0x60, 8):
    q = struct.unpack_from('<Q', img, off)[0]
    note = classify_q(q)
    mk = '<<<' if off == p else '    '
    if note or off == p:
        print(f'   {mk} [{off - p:+5d}] {q:#018x} {note}')

print('\n#### Update c2 tail raw bytes (pdata end may be odd)')
b = 0xbf1e40
e = 0xbf1e70
print('  ', img[b:e].hex(' '))
# disasm beyond pdata end
for i in md.disasm(img[0xbf1e5b:0xbf1e70], 0xbf1e5b):
    print(f'   0x{i.address:x}: {i.mnemonic} {i.op_str}')
# what fn follows c2?
i = None
import bisect
k = bisect.bisect_left(pdata.begins, 0xbf1e5e)
print('   next pdata entries:', [(hex(a), hex(bb)) for a, bb, _ in pdata.ents[k:k + 3]])

print('\n#### Update c3 call sites: containing fns')
for site in [0x13d02be, 0x13d7e3b]:
    f = pdata.fn_of(site)
    print(f'   call@{site:#x} in fn {tuple(hex(x) for x in f) if f else None}')
    # few ins before
    for i in list(md.disasm(img[site - 20:site + 5], site - 20))[-4:]:
        print(f'      0x{i.address:x}: {i.mnemonic} {i.op_str}')

print('\n#### get_inaccuracy: callee0x19a5720 head + data objects')
ins = list(md.disasm(img[0x19a5720:0x19a5720 + 0x60], 0x19a5720))
for i in ins[:24]:
    m = rip_target(i); extra = ''
    if m is not None and 0 <= m < len(img):
        st = cstr(img, m, 80)
        extra = f' ; ->0x{m:x}'
        if st and st.isprintable() and len(st) >= 4: extra += f' "{st[:70]}"'
    print(f'   0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')

def obj_dump(obj, label, depth=0):
    print(f'   obj {label} @0x{obj:x}:')
    words = struct.unpack_from('<8Q', img, obj) if obj + 64 <= len(img) else ()
    for i, q in enumerate(words):
        note = classify_q(q)
        print(f'      [{i}] {q:#018x} {note}')

gih = scan_text(text, text_rva, "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D ?? ?? ?? ?? 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 BA FF FF FF FF 45 33 C0")
for h in gih[:6]:
    disp = struct.unpack_from('<i', img, h + 15)[0]
    tgt = h + 19 + disp
    obj_dump(tgt, f'match {h:#x}')

print('\n#### scan ALL700 objects: first qword -> string?')
found = {}
kinds = collections.Counter()
for h in gih:
    disp = struct.unpack_from('<i', img, h + 15)[0]
    obj = h + 19 + disp
    if obj + 8 > len(img):
        kinds['oob'] += 1; continue
    q0 = struct.unpack_from('<Q', img, obj)[0]
    s = None
    if imagebase <= q0 < imagebase + len(img):
        rr = q0 - imagebase
        s = cstr(img, rr, 120)
    if s and s.isprintable() and len(s) >= 4:
        kinds['name'] += 1
        found.setdefault(s, []).append(h)
    else:
        kinds['noname'] += 1
print('   kinds:', dict(kinds))
hits_like = {k: v for k, v in found.items() if 'acc' in k.lower() or 'spread' in k.lower() or 'inacc' in k.lower()}
print('   inaccuracy-ish names:', {k: [hex(x) for x in v] for k, v in hits_like.items()})
print('   sample names:', list(found.items())[:15])

print('\n#### GetSessionSettings / StartMatchmaking family check')
for nm, pat in [
    ("GetSessionSettings", "48 89 5C 24 ?? 55 48 8B EC 48 83 EC 30 48 8D 05 ?? 46 FB FF"),
    ("StartMatchmaking", "40 55 48 8D AC 24 70 FF FF FF 48 81 EC 90 01 00 00 48 8B 0D ?? ?? ?? ?? 48 8B 01 FF 50 78 48 85 C0 0F 85 D8 05 00 00"),
]:
    hits = scan_text(text, text_rva, pat)
    print(f'   {nm}: n={len(hits)} {[hex(x) for x in hits[:8]]}')
