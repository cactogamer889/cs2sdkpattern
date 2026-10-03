"""Fold SAME-SIGNATURE duplicates only, keep everything else as its own row.

Rules:
- same (module, rva) + byte-identical needle + same kind (both code, i.e.
  raw/rel32 resolve, or both data, riprel) => true name twin, fold aliases;
- anything else (different needle, or OFFSET mixed with SIGNATURE) stays a
  separate row AND goes to tools/_collide_review.{json,txt} for subagent
  repair — an address collision is a suspect resolve, never an alias.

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
    out, seen_keys = [], set()
    for p in hits:
        k = (p['module'], p['rva'])
        if k in seen_keys:
            continue
        seen_keys.add(k)
        g = groups.get(k, [p])
        if len(g) == 1:
            out.append(p)
            continue
        prim = next((r for r in g if r['name'] in merged), g[0])
        others = [r for r in g if r is not prim]
        twins = [r for r in others
                 if r.get('pattern') == prim.get('pattern')
                 and kind(r) == kind(prim)]
        suspects = [r for r in others if r not in twins]
        if twins:
            al = list(prim.get('aliases') or [])
            for r in twins:
                if r['name'] not in al:
                    al.append(r['name'])
                for a in (r.get('aliases') or []):
                    if a not in al and a != prim['name']:
                        al.append(a)
            prim['aliases'] = al
            fold_report.append({'module': k[0], 'rva': hex(k[1]),
                                'primary': prim['name'],
                                'folded': [r['name'] for r in twins]})
        out.append(prim)
        # EVERY other member keeps its own row — offsets never fold into
        # signatures, differing needles are suspect resolves for repair.
        for r in suspects:
            out.append(r)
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
