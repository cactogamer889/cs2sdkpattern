import sys, struct, json, collections, bisect
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

img, imagebase, sects, dd_rva, dd_size = load_pe()
text_s = sect(sects, '.text'); text_rva, text_vsize = text_s['va'], text_s['vsize']
text = img[text_rva:text_rva + text_vsize]
pdata = Pdata(img, dd_rva, dd_size)
md = Cs(CS_ARCH_X86, CS_MODE_64)

def dis(b, e=None, maxins=80, label=''):
    if e is None:
        f = pdata.fn_of(b)
        if not f: print('  no fn', hex(b)); return
        # include split pdata continuation
        k = bisect.bisect_left(pdata.begins, f[1])
        e2 = f[1]
        while k < len(pdata.ents) and pdata.ents[k][0] == e2 and pdata.ents[k][0] <= b:
            e2 = pdata.ents[k][1]; k += 1
        e = e2
    print(f'--- {label} {b:#x}-{e:#x} ({e-b}B)')
    for n, i in enumerate(md.disasm(img[b:e], b)):
        if n >= maxins: print('  ...'); break
        m = rip_target(i); extra = ''
        if m is not None and 0 <= m < len(img):
            extra = f' ; ->0x{m:x}'
            st = cstr(img, m, 90)
            if st and st.isprintable() and len(st) >= 3: extra += f' "{st[:70]}"'
        print(f'  0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')

print('########## Update c2 FULL body (bf1e40..bf2017)')
dis(0xbf1e40, 0xbf2017, 90, 'c2')
print('\n########## Update c3 tail-end (last40 ins)')
f = pdata.fn_of(0x13ceda0)
ins = list(md.disasm(img[0x13ceda0:f[1]], 0x13ceda0))
for i in ins[-35:]:
    m = rip_target(i); extra = ''
    if m is not None and 0 <= m < len(img):
        extra = f' ; ->0x{m:x}'
        st = cstr(img, m, 90)
        if st and st.isprintable() and len(st) >= 3: extra += f' "{st[:70]}"'
    print(f'  0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')

print('\n########## get_inaccuracy thunk0x4ee00 FULL')
dis(0x4ee00, None, 60, 'githunk')

print('\n########## xrefs to gi objects (non-thunk refs)')
gi = scan_text(text, text_rva, "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D ?? ?? ?? ?? 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 BA FF FF FF FF 45 33 C0")
objs = []
for h in gi:
    disp = struct.unpack_from('<i', img, h + 15)[0]
    objs.append(h + 19 + disp)
# VA-ptr refs to thunks (tables) + object refs
def va_refs(target_rva, hay=None):
    needle = struct.pack('<Q', imagebase + target_rva)
    out = []
    if hay is None:
        s = 0
        while True:
            i = img.find(needle, s)
            if i < 0: break
            out.append(i); s = i + 1
    return out

for o in objs[:5]:
    rr = str_xrefs(text, text_rva, o)
    print(f'  obj {o:#x} code-xrefs={[hex(x) for x in rr[:10]]} n={len(rr)}')
# VA ptr refs to first10 thunks (where are they referenced?)
for h in gi[:10]:
    rr = va_refs(h)
    print(f'  thunk {h:#x} va-refs={[hex(x) for x in rr]}')

print('\n########## do any of700 appear in client.dll vtables?')
vt = json.load(open(r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\target\release\include\interfaces\vtables.json'))
cd = vt['modules']['client.dll']
rva2cls = {}
for n, c in cd.items():
    for m in c.get('methods', []):
        rva2cls.setdefault(m['rva'], []).append((n, m['index']))
gset = set(gi)
inv = [(r, v) for r, v in rva2cls.items() if r in gset]
print(f'  {len(inv)} of700 in vtables:')
for r, v in inv[:40]:
    print(f'    {r:#x} -> {v[:4]}{"..." if len(v) > 4 else ""} ({len(v)} classes)')

print('\n########## weapon vtable slots shared by ALL weapon classes (impl likely base) -> in gi set?')
weapons = {n: {m['index']: m['rva'] for m in c['methods']} for n, c in cd.items()
           if n.startswith(('C_AK47', 'C_DEagle', 'C_WeaponAWP', 'C_WeaponM4A1', 'C_WeaponGlock', 'C_WeaponP90', 'C_WeaponScout', 'C_WeaponSSG08', 'C_WeaponUMP45'))}
base = None
common = None
for n, ms in weapons.items():
    s = set(ms.keys())
    common = s if common is None else (common & s)
shared_same = []
for idx in sorted(common):
    vals = {weapons[n][idx] for n in weapons}
    if len(vals) == 1:
        r = next(iter(vals))
        shared_same.append((idx, r))
print(f'  shared identical slots: {len(shared_same)}; in gi-set:')
for idx, r in shared_same:
    if r in gset:
        print(f'    slot {idx} rva {r:#x} IN700-SET')
# also ANY vtable rva at all in gi set already printed above

print('\n########## class containing m_flInaccuracy fields (search hpp done separately)')
