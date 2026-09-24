import sys, struct, json, hashlib
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

img, imagebase, sects, dd_rva, dd_size = load_pe()
text_s = sect(sects, '.text'); text_rva, text_vsize = text_s['va'], text_s['vsize']
text = img[text_rva:text_rva + text_vsize]
pdata = Pdata(img, dd_rva, dd_size)
md = Cs(CS_ARCH_X86, CS_MODE_64)

def dis(b, nins=70):
    f = pdata.fn_of(b)
    e = f[1] if f else b + 0x200
    ins = list(md.disasm(img[b:e], b))
    print(f'--- fn 0x{b:x}-0x{e:x} ({e-b}B, {len(ins)} ins)')
    for n, i in enumerate(ins):
        if n >= nins: print('  ...'); break
        m = rip_target(i)
        extra = ''
        if m is not None and 0 <= m < len(img):
            extra = f' ; ->0x{m:x}'
            st = cstr(img, m, 90)
            if st and st.isprintable() and len(st) >= 3:
                extra += f' "{st[:80]}"'
        print(f'  0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')

print('################ USS target0xff8260')
dis(0xff8260)
print('\n################ USS alt0x10b79e0')
dis(0x10b79e0, 50)
print('\n################ VDCC target0xff8e90')
dis(0xff8e90)
print('\n################ GMSS target0xfa4da0')
dis(0xfa4da0)
print('\n################ Update c1 0xa3ed10')
dis(0xa3ed10, 60)
print('\n################ Update c2 0xbf1e40')
dis(0xbf1e40)
print('\n################ Update c3 0x13ceda0')
dis(0x13ceda0, 70)

print('\n################ VA-pointer refs for Update candidates (whole image)')
def va_refs(target_rva):
    needle = struct.pack('<Q', imagebase + target_rva)
    out = []
    s = 0
    while True:
        i = img.find(needle, s)
        if i < 0: break
        out.append(i)
        s = i + 1
    return out
for c in [0xa3ed10, 0xbf1e40, 0x13ceda0]:
    rr = va_refs(c)
    print(f'  c={c:#x} va-refs={[hex(x) for x in rr[:20]]} n={len(rr)}')

print('\n################ get_inaccuracy: first matches disasm + lea targets')
gih = scan_text(text, text_rva, "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D ?? ?? ?? ?? 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 BA FF FF FF FF 45 33 C0")
print('n=', len(gih), 'head=', [hex(x) for x in gih[:8]])
# group by containing function
groups = {}
for h in gih:
    f = pdata.fn_of(h)
    groups.setdefault(f[0] if f else None, []).append(h)
print('distinct fns:', len(groups), 'fns where hit==fn start:', sum(1 for k, v in groups.items() if k and k == v[0]))
# lea target of first3 matches
for h in gih[:4]:
    f = pdata.fn_of(h)
    print(f'\n--- match {h:#x} fn {f}')
    ins = list(md.disasm(img[h:h + 0x60], h))
    for n, i in enumerate(ins):
        if n >= 30: break
        m = rip_target(i)
        extra = ''
        if m is not None and 0 <= m < len(img):
            extra = f' ; ->0x{m:x}'
            st = cstr(img, m, 90)
            if st and st.isprintable() and len(st) >= 3: extra += f' "{st[:80]}"'
        print(f'  0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')
# byte-identity: hash fn bodies of the700
import collections
hs = collections.Counter()
for k in list(groups):
    if k is None: continue
    e = pdata.bounds(k)[1]
    hs[hashlib.sha1(img[k:e]).hexdigest()[:10]] += 1
print('\nbody-hash groups (top):', hs.most_common(10))
# where do lea targets point? sample20
tgt_types = collections.Counter()
for h in gih[:200]:
    ins = list(md.disasm(img[h + 20:h + 30], h + 20))
    # find the lea explicitly: bytes48 8D 0D at offset13? pattern:4C8BDC(3)4881EC6(6)33C0(2)488D0D(3)=offset11..13
    pass
# simpler: lea at h+14: opcode48 8D 0D starts at h+3+6+2=11?4C8BDC=3B,4881ECB8000000=6B(3..8),33C0=2B(9,10),488D0D at11..13, disp14..17
for h in gih[:60]:
    disp = struct.unpack_from('<i', img, h + 14)[0]
    tgt = h + 18 + disp
    st = cstr(img, tgt, 80) if 0 <= tgt < len(img) else None
    tgt_types[('str' if st and st.isprintable() and len(st) >= 3 else 'data' if 0 <= tgt < len(img) else 'oob')] += 1
    if st and st.isprintable() and len(st) >= 3:
        print(f'  match {h:#x} lea-> {tgt:#x} "{st[:70]}"')
print('lea target kinds (first60):', dict(tgt_types))
