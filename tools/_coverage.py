import json, re

d = json.load(open('tools/audit_groups_v2.json', encoding='utf-8'))
rows = d['rows']
covered = set()
for n, nds in d['dupnames'].items():
    for nd in nds:
        covered.add(n + '||' + nd)
for nd, names in d['same_needle'].items():
    for n in names:
        covered.add(n + '||' + nd)

covered_names = set()
for k in covered:
    covered_names.add(k.split('||')[0])
for names in d['rva_collisions'].values():
    covered_names.update(names)

JUNK = re.compile(r'(sub_[0-9A-Fa-f]+|_legacy|_old|_v2$|_v2_|_alt$|_alt_|_raw$|_tmp|_temp|^temp|^test|^asdf|^foo|^bar|^unknown|_unknown|TODO|xxx|placeholder|_handler$|_writer$|^hud$|Pointer|stuff)', re.I)
SNAKE = re.compile(r'^[a-z][a-z0-9]*(_[a-z0-9]+)+$')

rest_junk, rest_snake, total = [], [], 0
for r in rows:
    total += 1
    if r['name'] in covered_names:
        continue
    if JUNK.search(r['name']) or len(r['name']) < 4:
        rest_junk.append(r)
    elif SNAKE.match(r['name']):
        rest_snake.append(r)

print('total', total, 'covered(names)', len(covered_names))
print('\nUNCOVERED JUNK:', len(rest_junk))
for r in rest_junk:
    print(f"  {r['name']:45} n={r['n']} rva={hex(r['rva']) if r['rva'] else None}")
print('\nUNCOVERED snake primary:', len(rest_snake))
for r in rest_snake:
    print(f"  {r['name']:45} n={r['n']} rva={hex(r['rva']) if r['rva'] else None} ev={r['evidence'][:50]}")
