import json, sys
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')

p = r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\target\release\include\interfaces\vtables.json'
vt = json.load(open(p))
mods = vt['modules']
print('modules:', list(mods.keys()))

# rva -> list of (class, index, synthetic)
rva_map = {}
classes = {}
for mod, cls in mods.items():
    for cname, cinfo in cls.items():
        classes.setdefault(mod, {})[cname] = cinfo
        for m in cinfo.get('methods', []):
            rva_map.setdefault(m['rva'], []).append((mod, cname, m['index'], cinfo.get('synthetic', False), cinfo.get('vtable_rva')))

queries = {
 'Update_c1': 0xa3ed10, 'Update_c2': 0xbf1e40, 'Update_c3': 0x13ceda0,
 'GPM_first': 0xf8d9d0,
 'USS_c1': 0xfcb3f0, 'USS_c2': 0xfcc0b0, 'USS_c3': 0x1089720, 'USS_c4': 0x1089cd0, 'USS_c5': 0x108aef0, 'USS_c6': 0x108bee0,
 'GMSS_first': 0x152cc0,
 'VDCC_first': 0x4df60,
 'GIA_first': 0x4ee00,
}
gp = [0xf8d9d0,0xf8f810,0xf8f9b0,0xf90f00,0xf915e0,0xfa78d0,0xfa7aa0,0xfa7e20,0xfa8320,0xfa8650,0xfa8700,0xfa8d10,0xfa8ea0,0xfa9010,0xfa90c0,0xfa95c0,0xfa9850,0xfa9900,0xfab730,0xfab820,0xfab8d0,0xfb6a90,0xfb6b70,0xfc9cd0,0xfc9d70]
for i, a in enumerate(gp):
    queries[f'GP{i:02d}_{a:x}'] = a

for k, rva in queries.items():
    hits = rva_map.get(rva)
    if hits:
        for mod, cname, idx, syn, vtr in hits:
            print(f'{k:24s} rva=0x{rva:x} -> {mod} class={cname[:80]} slot={idx} synth={syn} vtable_rva={vtr}')
    else:
        print(f'{k:24s} rva=0x{rva:x} -> NOT IN ANY VTABLE')

# Source2ClientPrediction classes
for mod, cmap in classes.items():
    for cname, cinfo in cmap.items():
        if 'Prediction' in cname:
            ms = cinfo.get('methods', [])
            m96 = [m for m in ms if m['index'] == 96]
            print(f'PRED-CLASS {mod} {cname[:90]} nmethods={len(ms)} slot96={[hex(m["rva"]) for m in m96]}')
