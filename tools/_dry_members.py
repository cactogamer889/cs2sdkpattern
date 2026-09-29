import json, sys, importlib.util

spec = importlib.util.spec_from_file_location('aa', 'tools/_apply_actions.py')
# don't execute; replicate member_ids from module source by exec of its top part
src = open('tools/_apply_actions.py', encoding='utf-8').read()
cut = src.index('src = open(DB')
ns = {}
exec(src[:cut].replace("DB = 'src/patterns/database.rs'", "DB = ''"), ns)
member_ids = ns['member_ids']

aud = json.load(open('tools/audit_groups.json', encoding='utf-8'))
out = []
bad = 0
for f in ('tools/_actions2.json',):
    d = json.load(open(f, encoding='utf-8'))
    for key, a in (d.get('groups') or {}).items():
        act = a.get('action')
        if act not in ('merge', 'rename'):
            continue
        mem = member_ids(key)
        prim = a.get('primary')
        has_prim = any(m.split('||')[0] == prim for m in mem) if prim else True
        if not mem or (act == 'merge' and not has_prim):
            bad += 1
            out.append(f'BAD {key} {act} primary={prim} members={mem}')
        else:
            out.append(f'ok  {key} {act} members={len(mem)} prim_member={has_prim}')
out.append(f'bad={bad}')
open('tools/_check_report.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print('done')
