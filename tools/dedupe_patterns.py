"""Keep EVERY pattern row — no folding. Rows in == rows scanned (user rule).

Collisions (same module+rva, different needle) keep their own rows AND go to
tools/_collide_review.{json,txt} for subagent repair — an address collision is
a suspect resolve, never an alias.

Run AFTER dump (cargo run) + node site/scripts/copy-data.js + inject.
"""
import json, collections, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

KIND_CODE = {'raw', 'rel32', 'none'}
KIND_DATA = {'riprel'}

def kind(p):
    r = (p.get('resolve') or 'raw').lower()
    if r.startswith('riprel'):
        return 'data'
    if r.startswith('rel32'):
        return 'code'
    return 'code' if r in KIND_CODE else 'data'

tables = [json.load(open('tools/aliases_blegacy.json'))]
for extra in ('tools/aliases_harvested.json', 'tools/aliases_manual.json'):
    try:
        doc = json.load(open(extra))
        rows = doc.get('aliases', [])
        if rows and isinstance(rows[0], dict) and 'our_name' in rows[0]:
            for row in rows:
                tables.append({row['our_name']: [row['alias']]})
        else:
            for primary, aliases in rows.items():
                tables.append({primary: aliases})
    except FileNotFoundError:
        print(f'(absent: {extra})')
merged = collections.OrderedDict()
for tab in tables:
    for primary, aliases in tab.items():
        cur = merged.setdefault(primary, [])
        for a in aliases:
            if a != primary and a not in cur:
                cur.append(a)

targets = [
    'site/public/data/Patterns/patterns.json',
    'target/release/include/Patterns/patterns.json',
]
fold_report, review_report = [], []
for path in targets:
    data = json.load(open(path, encoding='utf-8'))
    hits = data['patterns']
    groups = collections.OrderedDict()
    for p in hits:
        if not isinstance(p.get('rva'), int):
            continue
        groups.setdefault((p['module'], p['rva']), []).append(p)
    # NO FOLDING: every row is emitted as-is; only report collisions.
    out = list(hits)
    for k, g in groups.items():
        if len(g) == 1:
            continue
        prim = next((r for r in g if r['name'] in merged), g[0])
        for r in g:
            if r is prim:
                continue
            # byte-identical twins need no repair — report differing needles only
            if r.get('pattern') == prim.get('pattern') and kind(r) == kind(prim):
                continue
            review_report.append({
                'module': k[0], 'rva': hex(k[1]), 'primary': prim['name'],
                'primary_kind': kind(prim), 'primary_resolve': prim.get('resolve'),
                'primary_needle': prim.get('pattern'),
                'name': r['name'], 'kind': kind(r),
                'resolve': r.get('resolve'), 'needle': r.get('pattern'),
            })
    before = len(hits)
    data['patterns'] = out
    json.dump(data, open(path, 'w', encoding='utf-8', newline='\n'),
              indent=2, ensure_ascii=False)
    print(f'{path}: {before} -> {len(out)} rows')

json.dump(fold_report, open('tools/_dedupe_report.json', 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
json.dump(review_report, open('tools/_collide_review.json', 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
with open('tools/_collide_review.txt', 'w', encoding='utf-8') as fh:
    for g in review_report:
        fh.write(f"### {g['name']} ({g['kind']}) {g['module']} {g['rva']}\n"
                 f"  collides with primary {g['primary']} ({g['primary_kind']})\n"
                 f"  own resolve={g['resolve']} needle={g['needle']}\n"
                 f"  primary resolve={g['primary_resolve']} needle={g['primary_needle']}\n")
print(f'same-signature twin folds: {len(fold_report)} groups')
print(f'collisions kept + queued for repair: {len(review_report)} '
      f'-> tools/_collide_review.txt')
