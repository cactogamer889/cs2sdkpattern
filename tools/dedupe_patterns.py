"""Fold duplicate pattern rows that resolve to the SAME (module, rva) into ONE
primary row whose aliases list carries every other name. Run AFTER
inject_pattern_aliases.py (reuses its tables to pick the primary)."""
import json, collections, sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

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
report = []
for path in targets:
    data = json.load(open(path, encoding='utf-8'))
    hits = data['patterns']
    groups = collections.OrderedDict()
    for p in hits:
        if not isinstance(p.get('rva'), int):
            continue
        groups.setdefault((p['module'], p['rva']), []).append(p)
    keep = set()
    folded = []
    out = []
    seen_keys = set()
    for p in hits:
        k = (p['module'], p['rva'])
        g = groups.get(k, [p])
        if len(g) == 1 or k in seen_keys:
            if k not in seen_keys:
                out.append(p)
                seen_keys.add(k)
            continue
        seen_keys.add(k)
        # primary: existing alias-table key in group, else first in list order
        prim = next((r for r in g if r['name'] in merged), g[0])
        others = [r for r in g if r is not prim]
        al = list(prim.get('aliases') or [])
        for r in others:
            if r['name'] not in al:
                al.append(r['name'])
            for a in (r.get('aliases') or []):
                if a not in al and a != prim['name']:
                    al.append(a)
        prim['aliases'] = al
        out.append(prim)
        folded.append({
            'module': k[0], 'rva': hex(k[1]), 'primary': prim['name'],
            'folded': [r['name'] for r in others],
        })
    before = len(hits)
    data['patterns'] = out
    json.dump(data, open(path, 'w', encoding='utf-8', newline='\n'),
              indent=2, ensure_ascii=False)
    print(f'{path}: {before} -> {len(out)} rows, {len(folded)} groups folded')
    report.extend(folded)

json.dump(report, open('tools/_dedupe_report.json', 'w', encoding='utf-8'),
          indent=1, ensure_ascii=False)
print(f'report: tools/_dedupe_report.json ({len(report)} groups)')
for f in report:
    print(' ', f['primary'], '<-', f['folded'], f['module'], f['rva'])
