import re, os
from collections import Counter

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

# all names (single-line + multiline)
names = re.findall(r'name:\s*"([^"]+)"', db)
dupes = [n for n, c in Counter(names).items() if c > 1]
print("DUPLICATES:", dupes if dupes else "none")

# multiline parse + raw scan
DLL_DIRS = [
    r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64',
    r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64',
]
def dll_path(name):
    for d in DLL_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p

entries = re.findall(r'name:\s*"([^"]+)"[^\n]*?module:\s*"([^"]+)"[^\n]*?needle:\s*"([^"]+)"', db)
entries2 = re.findall(r'name:\s*"([^"]+)",\s*\n\s*module:\s*"([^"]+)",\s*\n\s*needle:\s*"([^"]+)"', db)
# more flexible: name ... module ... needle within 3 lines
entries3 = []
for m in re.finditer(r'name:\s*"([^"]+)",(.{0,200}?)needle:\s*"([^"]+)"', db, re.S):
    name, mid, needle = m.groups()
    mm = re.search(r'module:\s*"([^"]+)"', mid)
    if mm:
        entries3.append((name, mm.group(1), needle))

all_e = {}
for n, mod, nd in entries + entries2 + entries3:
    all_e[n] = (mod, nd)

failing = set(l.strip() for l in open('failing_now2.txt', encoding='utf-8') if l.strip())

def rx_of(needle):
    out = []
    for t in needle.split():
        if t in ('?', '??'):
            out.append(b'..')
        else:
            out.append(re.escape(bytes([int(t, 16)])))
    return re.compile(b''.join(out))

cache = {}
print("\nSCAN:")
for name in sorted(failing):
    if name not in all_e:
        print(f'{name}: STILL_NOT_PARSED')
        continue
    mod, needle = all_e[name]
    path = dll_path(mod)
    if not path:
        print(f'{name}|{mod}: NO_DLL')
        continue
    if mod not in cache:
        cache[mod] = open(path, 'rb').read()
    try:
        n = len(rx_of(needle).findall(cache[mod]))
    except Exception as e:
        print(f'{name}|{mod}: BAD {e}')
        continue
    print(f'{name}|{mod}: n={n}')
