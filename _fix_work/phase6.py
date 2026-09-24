import sys, struct, json, collections
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

img, imagebase, sects, dd_rva, dd_size = load_pe()
text_s = sect(sects, '.text'); text_rva, text_vsize = text_s['va'], text_s['vsize']
text = img[text_rva:text_rva + text_vsize]
pdata = Pdata(img, dd_rva, dd_size)
md = Cs(CS_ARCH_X86, CS_MODE_64)

vt = json.load(open(r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\target\release\include\interfaces\vtables.json'))
cd = vt['modules']['client.dll']

print('#### base_fire_guns needles scan')
for nm, pat in [
    ("base", "48 8B 06 45 33 C0 33 D2 48 8B CE 0F 28 F8 FF 90"),
    ("alt", "49 8B 0F 45 33 C0 33 D2 44 0F 28 C0 4C 8B 89 F8"),
]:
    hits = scan_text(text, text_rva, pat)
    print(f'  {nm}: n={len(hits)} {[hex(x) for x in hits[:6]]}')

print('\n#### slot18 rvas across weapon classes')
s18 = collections.defaultdict(list)
for n, c in cd.items():
    for m in c.get('methods', []):
        if m['index'] == 18:
            s18[m['rva']].append(n)
for r, cls in sorted(s18.items()):
    print(f'  slot18={r:#x} nclasses={len(cls)} e.g. {cls[:6]}')

print('\n#### slot18 top-candidate body (majority rva)')
if s18:
    r = max(s18, key=lambda k: len(s18[k]))
    f = pdata.fn_of(r)
    print(f'  {r:#x} pdata={f} ({f[1]-f[0] if f else "?"}B)')
    for i in list(md.disasm(img[r:f[1]], r))[:70]:
        m = rip_target(i); extra = ''
        if m is not None and 0 <= m < len(img):
            extra = f' ; ->0x{m:x}'
            st = cstr(img, m, 60)
            if st and st.isprintable() and len(st) >= 3: extra += f' "{st[:50]}"'
        print(f'    0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')

print('\n#### gi thunks in vtables / va-refs / shared body check')
gi = scan_text(text, text_rva, "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D ?? ?? ?? ?? 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 BA FF FF FF FF 45 33 C0")
rva2cls = {}
for n, c in cd.items():
    for m in c.get('methods', []):
        rva2cls.setdefault(m['rva'], []).append((n, m['index']))
inv = [(r, rva2cls[r]) for r in gi if r in rva2cls]
print('  in-vtables:', [(hex(r), v[:3]) for r, v in inv])
# va refs to first few thunks
for h in gi[:6]:
    needle = struct.pack('<Q', imagebase + h)
    rr = []
    s = 0
    while True:
        i = img.find(needle, s)
        if i < 0: break
        rr.append(i); s = i + 1
    print(f'  thunk {h:#x} va-refs={[hex(x) for x in rr]}')

# body diff between two thunks (first162 bytes)
a, b = gi[0], gi[1]
fa, fb = pdata.fn_of(a), pdata.fn_of(b)
ba = img[a:fa[1]]; bb = img[b:fb[1]]
diffs = [k for k in range(min(len(ba), len(bb))) if ba[k] != bb[k]]
print(f'  thunk body a={a:#x}({len(ba)}B) b={b:#x}({len(bb)}B) diff-bytes={len(diffs)} first10={diffs[:10]}')

print('\n#### rest of thunk0x4ee00 after call@4ee5a')
for i in md.disasm(img[0x4ee5a:0x4ee82], 0x4ee5a):
    m = rip_target(i); extra = ''
    if m is not None and 0 <= m < len(img):
        extra = f' ; ->0x{m:x}'
        st = cstr(img, m, 60)
        if st and st.isprintable() and len(st) >= 3: extra += f' "{st[:50]}"'
    print(f'    0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')

print('\n#### Update c2 body after prologue (bf1e5e..bf2017)')
for i in list(md.disasm(img[0xbf1e5e:0xbf2017], 0xbf1e5e))[:60]:
    m = rip_target(i); extra = ''
    if m is not None and 0 <= m < len(img):
        extra = f' ; ->0x{m:x}'
        st = cstr(img, m, 60)
        if st and st.isprintable() and len(st) >= 3: extra += f' "{st[:50]}"'
    print(f'    0x{i.address:x}: {i.mnemonic:8s} {i.op_str}{extra}')
