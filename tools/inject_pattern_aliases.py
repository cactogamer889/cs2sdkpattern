"""Write the merged alias table into the published Patterns/patterns.json
(site + release include copy). Run after gen_pattern_aliases.py:
    python tools/inject_pattern_aliases.py
"""
import json, collections, sys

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
for path in targets:
    try:
        data = json.load(open(path, encoding='utf-8'))
    except FileNotFoundError:
        print(f'skip (absent): {path}')
        continue
    hits = data.get('patterns') or data.get('entries') or []
    key = 'patterns' if 'patterns' in data else 'entries'
    # every published row name is an exclusive primary: an alias matching another
    # row's name is ambiguous, so it is dropped instead of injected
    name_set = {p['name'] for p in hits}
    applied = 0
    for p in hits:
        keep = []
        for a in list(p.get('aliases') or []) + merged.get(p['name'], []):
            if a != p['name'] and a not in name_set and a not in keep:
                keep.append(a)
        if keep != (p.get('aliases') or []):
            applied += 1
        p['aliases'] = keep
    json.dump(data, open(path, 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)
    print(f'{path}: {applied} aliased / {len(hits)} total ({key})')
