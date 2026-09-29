"""Rekey display names -> real database names.

src/patterns/mod.rs used to strip class prefixes for output (display_name);
that is removed, so the published patterns.json and the alias sources must
use the real db names. Alias sources are rekeyed by the display map; json is
rekeyed by needle (deterministic even when display names collided).
"""
import json, re

src = open('src/patterns/database.rs', encoding='utf-8').read()
db_rows = [(m.group(1), m.group(2)) for m in
           re.finditer(r'name:\s*"([^"]+)",\s*\n\s*module:\s*"[^"]+",\s*\n\s*needle:\s*"([^"]+)"', src)]
db_names = [n for n, _ in db_rows]
raw_set = set(db_names)
print(f'db entries: {len(db_names)}')

def display_name(raw):
    if raw.is_empty if False else False:
        pass
    if '::' in raw:
        raw = raw.rsplit('::', 1)[1]
    if raw.startswith(('m_', 'dw', 'g_', 'C_')) or raw.endswith('_t'):
        return raw
    parts = [p for p in raw.split('_') if p]
    if len(parts) > 1:
        head = parts[0]
        hc = head[:2]
        if len(hc) >= 2 and hc[0] in 'CI' and hc[1].isupper():
            rest = '_'.join(parts[1:])
            if rest[:1].isupper():
                return rest
    return raw

# unique display -> raw
disp_map = {}
for n in db_names:
    d = display_name(n)
    disp_map.setdefault(d, []).append(n)

def to_raw(name):
    if name in raw_set:
        return name, False
    cands = disp_map.get(name, [])
    if len(cands) == 1:
        return cands[0], True
    return name, len(cands)  # 0 = orphan (dropped later), >1 = ambiguous

# ---- alias sources ----
orphan = []
for path in ('tools/aliases_blegacy.json', 'tools/aliases_harvested.json', 'tools/aliases_manual.json'):
    doc = json.load(open(path, encoding='utf-8'))
    changed = 0
    if isinstance(doc, dict) and 'aliases' in doc and doc['aliases'] and isinstance(doc['aliases'][0], dict):
        for row in doc['aliases']:
            new, how = to_raw(row['our_name'])
            if how is True:
                row['our_name'] = new; changed += 1
            elif how not in (False, True) or (how is False and new not in raw_set):
                orphan.append((path, row['our_name'], row['alias']))
    elif isinstance(doc, dict):
        # primary -> [aliases]
        newdoc = {}
        for primary, aliases in doc.items():
            if primary.startswith('_'):
                newdoc[primary] = aliases; continue
            new, how = to_raw(primary)
            if how is True:
                changed += 1
            if how is True:
                new = new
            if new in newdoc:
                newdoc[new].extend(a for a in aliases if a not in newdoc[new])
            else:
                newdoc[new] = aliases
            if how is False and new not in raw_set:
                orphan.append((path, primary, None))
        doc = newdoc
    json.dump(doc, open(path, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False)
    print(f'{path}: rekeyed {changed}')

if orphan:
    print('orphans (no unique raw match):')
    for o in orphan:
        print('  ', o)

# ---- published json: rekey by needle ----
def ntok(s):
    return ' '.join('?' if '?' in t else t.upper() for t in s.split())

needle_map = {}
for n, nd in db_rows:
    needle_map.setdefault(ntok(nd), []).append(n)

renamed = ambiguous = unmoved = 0
for path in ('site/public/data/Patterns/patterns.json', 'target/release/include/Patterns/patterns.json'):
    try:
        doc = json.load(open(path, encoding='utf-8'))
    except FileNotFoundError:
        continue
    for p in doc['patterns']:
        key = ntok(p.get('pattern', ''))
        cands = needle_map.get(key, [])
        if p['name'] in raw_set:
            unmoved += 1
            continue
        if len(cands) == 1:
            p['name'] = cands[0]; renamed += 1
        elif len(cands) > 1:
            ambiguous += 1
        else:
            unmoved += 1
    json.dump(doc, open(path, 'w', encoding='utf-8', newline='\n'), indent=2, ensure_ascii=False)
print(f'json: renamed {renamed}, ambiguous-needle {ambiguous}, unmoved {unmoved}')
