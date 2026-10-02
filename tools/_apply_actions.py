"""Apply audit verdicts (_actions1..6.json) to src/patterns/database.rs.

Group actions (audit_groups.json rva keys):
  merge   -> keep primary's entry, delete other member entries, all member names
             (+ explicit aliases) become alias rows (rotating search)
  rename  -> rewrite `name:` on the renames-keyed entry, delete the other member
             entries (they are the same function), alias rows = member names +
             old names
  keep*   -> nothing
Entry actions (_actions4..6): rename one entry by id, or keep.
Id = "<name>||<needle>" as in audit_groups.json.
"""
import json, re, sys

DB = 'src/patterns/database.rs'
MAN = 'tools/aliases_manual.json'

audit = json.load(open('tools/audit_groups.json', encoding='utf-8'))  # v1: entries + rva_collisions
audit_v2 = json.load(open('tools/audit_groups_v2.json', encoding='utf-8'))

def member_ids(rva_key):
    ids = []
    for name in audit['rva_collisions'].get(rva_key, []):
        for e in audit['entries'].get(name, []):
            if e.get('rva') is not None and hex(e['rva']) == rva_key:
                ids.append(name + '||' + e['needle'])
            elif e.get('n') != 1:
                # rva unknown in v1 rows: fall back to v2 rows
                for r in audit_v2['rows']:
                    if r['name'] == name and r['needle'] == e['needle'] and r['rva'] is not None and hex(r['rva']) == rva_key:
                        ids.append(name + '||' + r['needle'])
    # fallback: name-only (rare: needle drifted)
    if not ids:
        for name in audit['rva_collisions'].get(rva_key, []):
            for r in audit_v2['rows']:
                if r['name'] == name and r['rva'] is not None and hex(r['rva']) == rva_key:
                    ids.append(name + '||' + r['needle'])
    return ids

src = open(DB, encoding='utf-8').read()
arr_m = re.search(r'pub static CS2_PATTERNS: &\[Pattern\] = &\[', src)
head = src[:arr_m.end()]
rest = src[arr_m.end():]
end_m = re.search(r'\n\];', rest)
body, tail = rest[:end_m.start()], rest[end_m.start():]

block_re = re.compile(r'\n    Pattern \{.*?\n    \},[^\n]*', re.S)
blocks = block_re.findall(body)
between = block_re.split(body)
assert between[0] in ('\n', ''), repr(between[0][:40])

def bid_of(block):
    n = re.search(r'name: "([^"]+)"', block)
    nd = re.search(r'needle: "([^"]+)"', block)
    return (n.group(1) + '||' + nd.group(1)) if n and nd else None

index = {}
for b in blocks:
    index.setdefault(bid_of(b), []).append(b)

actions = []
files = []
import glob as _glob
for f in sorted(_glob.glob('tools/_actions*.json')):
    d = json.load(open(f, encoding='utf-8'))
    files.append(f)
    for grp, a in (d.get('groups') or {}).items():
        actions.append((f, 'grp', grp, a))
    for nm, a in (d.get('dupnames') or {}).items():
        actions.append((f, 'dup', nm, a))
    for k, a in (d.get('entries') or {}).items():
        actions.append((f, 'ent', k, a))

alias_rows = []
delete_ids, renames, problems = set(), {}, []
ev_of = {}

def ev_str(a):
    e = a.get('evidence')
    if isinstance(e, list):
        e = ' | '.join(str(x) for x in e)
    return re.sub(r'\s+', ' ', str(e or '')).strip()

for f, kind, key, a in actions:
    act = a.get('action')
    label = f'{f}:{kind}:{key}'
    if act and act.startswith('keep'):
        print(f'keep          {label}')
        continue
    if act == 'merge':
        primary = a.get('primary')
        members = member_ids(key) if kind == 'grp' else []
        if not primary:
            problems.append((label, 'merge w/o primary')); continue
        if not members:
            problems.append((label, 'merge w/o members for ' + key)); continue
        keep = next((m for m in members if m.split('||')[0] == primary), None)
        if keep is None:
            # primary exists under different needle spelling -> keep first member? no: must exist
            problems.append((label, f'primary {primary} not a member ({members})')); continue
        for m in members:
            if m == keep:
                continue
            if m not in index:
                problems.append((label, 'unknown member id ' + m)); continue
            delete_ids.add(m)
            alias_rows.append((primary, m.split('||')[0]))
        for al in (a.get('aliases') or []):
            if al != primary:
                alias_rows.append((primary, al))
        print(f'merge         {label}: {primary} <- {len(members)-1}')
    elif act == 'rename':
        ren = dict(a.get('renames') or {})
        if kind == 'ent' and a.get('new_name'):
            ren[key] = a['new_name']
        if not ren:
            problems.append((label, 'rename w/o map')); continue
        members = member_ids(key) if kind == 'grp' else []
        keep_ids = set()
        for k, newname in ren.items():
            if k not in index or len(index[k]) != 1:
                problems.append((label, 'bad rename id ' + k)); continue
            old = k.split('||')[0]
            blk = index[k][0]
            nblk = re.sub(r'(name: ")' + re.escape(old) + '(")', lambda m: m.group(1) + newname + m.group(2), blk, count=1)
            ev = ev_str(a)
            if ev:
                nblk = re.sub(r'    \},[^\n]*$', lambda m: '    }, // ' + ev[:110], nblk)
            index[k][0] = nblk
            renames[k] = newname
            keep_ids.add(k)
            ev_of[k] = ev
            alias_rows.append((newname, old))
        # same-function siblings in the group die; names become aliases
        prim = a.get('primary') or next(iter(ren.values()))
        for m in members:
            if m in keep_ids:
                continue
            if m in delete_ids:
                continue
            if m not in index:
                continue
            delete_ids.add(m)
            alias_rows.append((prim, m.split('||')[0]))
        for al in (a.get('aliases') or []):
            if al != prim:
                alias_rows.append((prim, al))
        print(f'rename        {label}: {list(ren.values())} (+{len(members)-len(keep_ids)} siblings deleted)')
    elif act == 'delete':
        for k in (a.get('delete') or []):
            if k in index:
                delete_ids.add(k); print(f'delete        {label}: {k.split("||")[0]}')
            else:
                problems.append((label, 'unknown id ' + k))
    else:
        problems.append((label, 'unknown action ' + str(act)))

if problems:
    open('tools/_check_report.txt', 'w', encoding='utf-8', newline='\n').write(
        '\n'.join(f'{l} :: {m}' for l, m in problems))
    print('PROBLEMS:', len(problems))
    sys.exit(1)

# collapse: never delete a block we also renamed (renamed keep wins over sibling delete)
delete_ids -= set(renames.keys())

new_blocks = []
deleted = 0
for b in blocks:
    k = bid_of(b)
    if k in delete_ids:
        deleted += 1
        continue
    new_blocks.append(index.get(k, [b])[0])

open(DB, 'w', encoding='utf-8', newline='\n').write(head + between[0] + ''.join(new_blocks) + tail)

try:
    man = json.load(open(MAN, encoding='utf-8'))
except FileNotFoundError:
    man = {'aliases': []}
added = 0
for prim, al in alias_rows:
    if not prim or not al or prim == al:
        continue
    if any(r.get('our_name') == prim and r.get('alias') == al for r in man['aliases']):
        continue
    man['aliases'].append({'our_name': prim, 'alias': al})
    added += 1
json.dump(man, open(MAN, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False)

msg = f'applied from {len(files)} files: deleted {deleted}, renamed {len(renames)}, alias rows +{added}'
open('tools/_check_report.txt', 'w', encoding='utf-8', newline='\n').write(msg)
print(msg)
