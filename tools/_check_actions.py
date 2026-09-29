"""Cross-validate _actions1..6.json: schema, id keys exist, no cross-file id conflicts,
no cheat-source names, primaries present."""
import json, re, sys, glob

aud = json.load(open('tools/audit_groups_v2.json', encoding='utf-8'))
rows = aud['rows']
valid_ids = {r['name'] + '||' + r['needle'] for r in rows}

CHEATY = re.compile(r'(aimware|neverlose|gamesense|fatality|onetap|aimstar|projectserega|charlatan|nemesis|phantomfx|\bgsx?\b)', re.I)

seen = {}
problems = []
files = sorted(glob.glob('tools/_actions*.json'))
print('files:', files)
for f in files:
    d = json.load(open(f, encoding='utf-8'))
    for section in ('groups', 'dupnames', 'entries'):
        for key, a in (d.get(section) or {}).items():
            label = f'{f}:{section}:{key}'
            act = a.get('action')
            if act in ('merge', 'rename', 'delete'):
                pass
            elif act and act.startswith('keep'):
                continue
            else:
                problems.append((label, 'bad action ' + str(act)))
                continue
            ids = []
            if section == 'groups':
                ids = a.get('delete') or []
                ids += list((a.get('renames') or {}).keys())
                if act == 'merge' and not (a.get('primary')):
                    problems.append((label, 'merge w/o primary'))
                if act == 'merge' and not ids and key not in aud['rva_collisions']:
                    problems.append((label, 'merge w/o delete ids and group key not in audit'))
            elif section == 'dupnames':
                ids += list((a.get('renames') or {}).keys())
                ids += a.get('delete') or []
            elif section == 'entries':
                ids += [key]
                if act == 'rename' and not a.get('new_name'):
                    problems.append((label, 'rename w/o new_name'))
            for i in ids:
                if i not in valid_ids:
                    problems.append((label, 'unknown id ' + i[:80]))
                if i in seen and seen[i] != label:
                    problems.append((label, 'CONFLICT with ' + seen[i]))
                seen[i] = label
            for nm in [a.get('primary') or ''] + list((a.get('renames') or {}).values()) + [a.get('new_name') or '']:
                if nm and CHEATY.search(nm):
                    problems.append((label, 'cheaty name ' + nm))

# primaries must themselves be an existing entry id (or same-group name)
out = []
out.append('id-level actions seen: %d' % len(seen))
if problems:
    out.append('PROBLEMS: %d' % len(problems))
    for p in problems[:60]:
        out.append('  %s :: %s' % p)
else:
    out.append('OK no problems')
open('tools/_check_report.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print('\n'.join(out))
