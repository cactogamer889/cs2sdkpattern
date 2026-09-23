import re, os

DLL_DIRS = [
    r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64',
    r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64',
]
def dll_path(name):
    for d in DLL_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

with open('failing_now.txt', encoding='utf-8') as fh:
    pass  # stale

# get entries name/module/needle
entries = re.findall(r'name:\s*"([^"]+)"[^\n]*?module:\s*"([^"]+)"[^\n]*?needle:\s*"([^"]+)"', db)
# multiline entries
entries2 = re.findall(r'name:\s*"([^"]+)",\s*\n\s*module:\s*"([^"]+)",\s*\n\s*needle:\s*"([^"]+)"', db)
all_entries = {n: (m, nd) for n, m, nd in entries + entries2}

failing = set(l.strip() for l in open('failing_now2.txt', encoding='utf-8') if l.strip())

def needle_regex(needle):
    toks = needle.split()
    out = []
    for t in toks:
        if t in ('?', '??'):
            out.append(b'..')  # 1 byte
        else:
            out.append(re.escape(bytes([int(t, 16)])))
    return re.compile(b''.join(out))

cache = {}
for name in sorted(failing):
    if name not in all_entries:
        print(f'{name}: NOT_IN_DB_PARSE')
        continue
    mod, needle = all_entries[name]
    path = dll_path(mod)
    if not path:
        print(f'{name}|{mod}: NO_DLL')
        continue
    if mod not in cache:
        cache[mod] = open(path, 'rb').read()
    data = cache[mod]
    try:
        rx = needle_regex(needle)
    except Exception as e:
        print(f'{name}|{mod}: BAD_NEEDLE {e}')
        continue
    n = len(rx.findall(data))
    print(f'{name}|{mod}: n={n}')
