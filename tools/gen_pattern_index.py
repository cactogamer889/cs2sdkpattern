"""Generate PATTERNS_INDEX.md — a per-pattern record kept in the repo.

Every pattern: name, module, status (found/missing/pending), RVA, resolve,
full needle, aliases and the evidence comment from database.rs. When a CS2
update breaks a pattern, this file is the reference for what it looked like
and where it pointed, so re-deriving starts from known-good bytes.

Run after every dump (needs the current Patterns/patterns.json for RVAs):
    python tools/gen_pattern_index.py
"""
import json, re, sys, os

DB = 'src/patterns/database.rs'
JSONS = ['site/public/data/Patterns/patterns.json']

# ---- parse database.rs ----
src = open(DB, encoding='utf-8').read()
entries = []
pending_comments = []
cur = None
for line in src.splitlines():
    s = line.strip()
    if cur is None:
        m = re.match(r'^//\s*(.*)$', s)
        if m:
            pending_comments.append(m.group(1))
            continue
        if s.startswith('Pattern {'):
            cur = {'evidence': list(pending_comments)}
            pending_comments = []
            continue
        if s and not s.startswith('//'):
            pending_comments = []
        continue
    m = re.match(r'^(name|module|needle|resolve|extra_off|prototype):\s*(.+?)(?:,)?$', s)
    if m:
        cur[m.group(1)] = m.group(2).strip().strip(',').strip('"')
        continue
    m = re.match(r'^resolve:\s*RipRel\s*\{\s*rel_off:\s*(\d+)\s*\}', s)
    if m:
        cur['resolve'] = f'RIPREL_{m.group(1)}'
        continue
    # trailing comment on the closing line carries the main evidence note
    m = re.match(r'^\},?\s*//\s*(.*)$', s)
    if m:
        cur['evidence'].append(m.group(1))
        entries.append(cur)
        cur = None
        pending_comments = []
        continue
    if s in ('},', '}'):
        entries.append(cur)
        cur = None
        pending_comments = []
if cur:
    entries.append(cur)

# resolve variants written multi-line / differently
for e in entries:
    r = e.get('resolve', 'NONE')
    if 'RipRel' in r or 'Rip' in r:
        e['resolve'] = 'RIPREL'
    elif 'Rel32' in r:
        e['resolve'] = 'REL32'
    elif 'ScanBack' in r:
        e['resolve'] = 'RAW_SCANBACK'
    elif r in ('NONE', 'None', ''):
        e['resolve'] = 'NONE'

# ---- overlay last dump (by name, fallback: normalized needle — names were
# renamed in database.rs after the last dump) ----
status = {}
status_by_needle = {}
for path in JSONS:
    try:
        data = json.load(open(path, encoding='utf-8'))
    except FileNotFoundError:
        print(f'warn: {path} missing', file=sys.stderr)
        continue
    for p in data.get('patterns', []):
        rec = {
            'found': bool(p.get('rva')) and not p.get('err'),
            'err': p.get('err'),
            'rva': p.get('rva'),
            'va': p.get('va'),
            'aliases': p.get('aliases') or [],
            'prototype': p.get('prototype') or '',
        }
        status.setdefault(p['name'], rec)
        # token-wise normalization so '?' and '??' compare equal
        key = ' '.join('?' if '?' in t else t.upper() for t in p.get('pattern', '').split())
        status_by_needle.setdefault(key, rec)

def lookup(name, needle):
    rec = status.get(name)
    if rec:
        return rec
    key = ' '.join('?' if '?' in t else t.upper() for t in (needle or '').split())
    rec = dict(status_by_needle.get(key)) if status_by_needle.get(key) else None
    if rec is None:
        rec = {'found': False, 'err': None, 'rva': None, 'va': None,
               'aliases': [], 'prototype': ''}
        rec['_db_only'] = True
    if not rec.get('aliases'):
        rec['aliases'] = static_aliases.get(name, [])
    return rec

# static alias table (database.rs const) — applies even to entries the last
# dump has not seen yet
static_aliases = {}
for m in re.finditer(r'\("([^"]+)",\s*&\[([^\]]*)\]\)', src):
    primary, body = m.group(1), m.group(2)
    static_aliases[primary] = re.findall(r'"([^"]+)"', body)

total = len(entries)
found = sum(1 for e in entries if (lookup(e['name'], e.get('needle')) or {}).get('found'))
missing = [e['name'] for e in entries if (lookup(e['name'], e.get('needle')) or {}).get('err')]
pending = [e['name'] for e in entries
           if (lookup(e['name'], e.get('needle')) or {}).get('_db_only')]

lines = [
    '# Patterns index',
    '',
    f'Total: {total} · found: {found} · missing: {len(missing)} · pending dump: {len(pending)}',
    '',
    'Regenerate after every dump: `python tools/gen_pattern_index.py`.',    'Each entry keeps the exact needle + evidence + last known RVA, so a stale',
    'pattern can be re-derived from bytes instead of starting blind.',
    '',
]
if missing:
    lines += ['## Missing (not found on last dump)', ''] + [f'- {n}' for n in missing] + ['']
if pending:
    lines += ['## Pending (in database.rs, not yet in a dump)', ''] + [f'- {n}' for n in pending] + ['']

bymod = {}
for e in entries:
    bymod.setdefault(e.get('module', '?'), []).append(e)

for mod in sorted(bymod):
    group = sorted(bymod[mod], key=lambda e: e.get('name', '').lower())
    lines.append(f'## {mod} ({len(group)})')
    lines.append('')
    for e in group:
        st = lookup(e['name'], e.get('needle'))
        if st is None:
            head = 'pending dump'
        elif st.get('_db_only'):
            head = 'pending dump (not in last dump)'
        elif st['found']:
            head = f"found · rva `0x{st['rva']:X}` · va `0x{st['va']:X}`"
        else:
            head = f"MISSING · {st['err']}"
        lines.append(f"### {e['name']}")
        lines.append(f'- {head} · resolve `{e.get("resolve", "NONE")}` · extra `0x{int(e.get("extra_off", "0"), 0):X}`')
        if st and st['aliases']:
            lines.append(f"- aliases: {', '.join(st['aliases'])}")
        if e.get('prototype'):
            lines.append(f"- prototype: `{e['prototype']}`")
        lines.append(f"- needle: `{e.get('needle', '')}`")
        for c in e.get('evidence', []):
            if c.strip():
                lines.append(f'- evidence: {c.strip()}')
        lines.append('')

open('docs/PATTERNS_INDEX.md', 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
print(f'docs/PATTERNS_INDEX.md: {total} entries, {found} found, {len(missing)} missing, {len(pending)} pending')
