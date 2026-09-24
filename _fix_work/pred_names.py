import json, sys
p = r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\target\release\include\interfaces\vtables.json'
vt = json.load(open(p))
cd = vt['modules']['client.dll']
for cls in ['Source2ClientPrediction001', 'CPrediction']:
    info = cd.get(cls)
    if not info:
        print(cls, 'MISSING'); continue
    print(f'=== {cls} vtable_rva={info["vtable_rva"]} synth={info.get("synthetic")} n={len(info["methods"])}')
    for m in sorted(info['methods'], key=lambda m: m['index']):
        print(f'  [{m["index"]:3d}] rva=0x{m["rva"]:x} {str(m.get("name"))[:110]}')
