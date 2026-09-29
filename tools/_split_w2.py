import json

d = json.load(open('tools/audit_groups_v2.json', encoding='utf-8'))
rows = d['rows']
covered_names = set()
for n in d['dupnames']:
    covered_names.add(n)
for names in d['same_needle'].values():
    covered_names.update(names)
for names in d['rva_collisions'].values():
    covered_names.update(names)

import re
JUNK = re.compile(r'(sub_[0-9A-Fa-f]+|_legacy|_old|_v2$|_v2_|_alt$|_alt_|_raw$|_tmp|_temp|^temp|^test|^asdf|^foo|^bar|^unknown|_unknown|TODO|xxx|placeholder|_handler$|_writer$|^hud$|Pointer|stuff)', re.I)
SNAKE = re.compile(r'^[a-z][a-z0-9]*(_[a-z0-9]+)+$')

target = []
for r in rows:
    if r['name'] in covered_names:
        continue
    if JUNK.search(r['name']) or len(r['name']) < 4 or SNAKE.match(r['name']):
        target.append({k: r[k] for k in ('name', 'module', 'needle', 'resolve', 'n', 'rva', 'evidence')})

print('total targets', len(target))
n = 3
chunks = [target[i::n] for i in range(n)]
for i, c in enumerate(chunks, 1):
    json.dump(c, open(f'tools/_w2_{i}.json', 'w', encoding='utf-8', newline='\n'), indent=1)
    print(f'_w2_{i}.json:', len(c))
