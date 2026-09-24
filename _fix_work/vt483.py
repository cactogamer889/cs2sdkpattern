import sys, json
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *

vt = json.load(open(r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\target\release\include\interfaces\vtables.json'))
cd = vt['modules']['client.dll']

big = [(n, c) for n, c in cd.items() if len(c.get('methods', [])) >= 400]
print(f'classes with >=400 methods: {len(big)}')
for n, c in sorted(big, key=lambda x: -len(x[1]['methods']))[:40]:
    ms = c['methods']
    idxs = sorted(m['index'] for m in ms)
    print(f'  {n[:80]} n={len(ms)} max_idx={max(idxs)} vtable_rva={c["vtable_rva"]}')

# candidate weapon classes and slot483
for n, c in cd.items():
    if not n.startswith(('C_Weapon', 'C_CSWeapon', 'C_BaseWeapon', 'CWeapon', 'C_AK', 'C_Deagle')) and 'Weapon' not in n:
        continue
    ms = {m['index']: m['rva'] for m in c.get('methods', [])}
    if 483 in ms or len(ms) >= 400:
        print(f'WEAPON {n[:70]} n={len(ms)} slot483={hex(ms[483]) if 483 in ms else None}')

# also any class whose slot483 exists
any483 = [(n, c) for n, c in cd.items() if any(m['index'] == 483 for m in c.get('methods', []))]
print(f'\nclasses with slot483: {len(any483)}')
for n, c in any483[:30]:
    m = [m for m in c['methods'] if m['index'] == 483][0]
    print(f'  {n[:80]} n={len(c["methods"])} rva={hex(m["rva"])}')
