import sys, struct, json
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

img, imagebase, sects, dd_rva, dd_size = load_pe()
text_s = sect(sects, '.text'); text_rva, text_vsize = text_s['va'], text_s['vsize']
text = img[text_rva:text_rva + text_vsize]
pdata = Pdata(img, dd_rva, dd_size)
md = Cs(CS_ARCH_X86, CS_MODE_64)

def dis(b, e, label, maxins=64):
    ins = list(md.disasm(img[b:e], b))
    print(f'--- {label} fn=0x{b:x}-0x{e:x} ({e - b}B)')
    for n, i in enumerate(ins):
        if n >= maxins: print('  ...'); break
        m = rip_target(i)
        extra = ''
        if m is not None and 0 <= m < len(img):
            extra = f' ; ->0x{m:x}'
            st = cstr(img, m, 90)
            if st and st.isprintable() and len(st) >= 2:
                extra += f' "{st[:70]}"'
        print(f'  0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')

def refs(target_rva):
    """rip-rel / E8 refs to a target (fn address-taken or called)."""
    hits = str_xrefs(text, text_rva, target_rva)
    out = []
    for h in hits:
        # decode opcode at h-5 (E8) or search back a few bytes for lea
        ctx = []
        for back in range(2, 9):
            a = h - back
            if a < text_rva: continue
            insns = list(md.disasm(img[a:a + back + 1], a))
            if len(insns) == 1 and insns[0].address == a and insns[0].size == back:
                ctx.append((insns[0].mnemonic, insns[0].address))
        out.append((h, ctx))
    return out

print('################ USS second registration desc + pkg')
print('desc@0x1cfaa10:', repr(cstr(img, 0x1cfaa10, 120)))
print('around name@0x1cf05c8 region pkg? try find pkg names: ')
# print registration blocks around 0x108b327 (second site) wider
ins = list(md.disasm(img[0x108aef0:0x108aef0 + 0x200], 0x108aef0))
for i in ins[:70]:
    m = rip_target(i); extra = ''
    if m is not None and 0 <= m < len(img):
        st = cstr(img, m, 90)
        extra = f' ; ->0x{m:x}'
        if st and st.isprintable() and len(st) >= 3: extra += f' "{st[:70]}"'
    print(f'  0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')

print('\n################ what fns do the6 USS matches belong to?')
for h in [0xfcb3f0, 0xfcc0b0, 0x1089720, 0x1089cd0, 0x108aef0, 0x108bee0]:
    f = pdata.fn_of(h)
    print(f'  match {h:#x} -> fn {f}')

print('\n################ GMSS target membership in667 matches')
gmss_hits = scan_text(text, text_rva, "40 53 48 83 EC ? 8B 15 ? ? ? ? 48 8B D9 65 48 8B 04 25 ? ? ? ? B9")
print('  target 0xfa4da0 in hits:', 0xfa4da0 in gmss_hits, ' | hits head:', [hex(x) for x in gmss_hits[:4]], 'n=', len(gmss_hits))
print('  0xfa4da0 pdata:', pdata.fn_of(0xfa4da0))

print('\n################ VDCC target membership in529 matches')
vdcc_hits = scan_text(text, text_rva, "4C 8B DC 48 83 EC 68 48 8D 05 ?? ?? ?? ?? 45 33 C9 49 89 43 E8")
print('  target 0xff8e90 in hits:', 0xff8e90 in vdcc_hits, 'n=', len(vdcc_hits))
print('  0xff8e90 pdata:', pdata.fn_of(0xff8e90))

print('\n################ Update candidates: refs')
for c in [0xa3ed10, 0xbf1e40, 0x13ceda0]:
    f = pdata.fn_of(c)
    rr = refs(c)
    print(f'  cand {c:#x} pdata={f} refs={[(hex(h), [m for m, _ in c2]) for h, c2 in rr[:12]]} nrefs={len(rr)}')

print('\n################ registration-like refs for Update candidates (lea-only view)')
