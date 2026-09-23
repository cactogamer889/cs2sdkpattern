import re, os

def display_name(raw):
    if not raw:
        return raw
    if '::' in raw:
        return raw[raw.rfind('::')+2:]
    if raw.startswith(('m_', 'g_', 'C_')) or raw.startswith('dw') or raw.endswith('_t'):
        return raw
    parts = [p for p in raw.split('_') if p]
    if len(parts) > 1:
        head = parts[0]
        if len(head) >= 2 and head[0] in 'CI' and head[1].isupper():
            rest = '_'.join(parts[1:])
            if rest and rest[0].isupper():
                return rest
    return raw

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

# parse all entries with display mapping
entries = []
for m in re.finditer(r'name:\s*"([^"]+)",\s*module:\s*"([^"]+)",\s*needle:\s*"([^"]+)"', db.replace('\n', ' ').replace('        ', ' ')):
    entries.append(m.groups())
# fallback multi-space-tolerant
if len(entries) < 700:
    entries = re.findall(r'name:\s*"([^"]+)"\s*,\s*module:\s*"([^"]+)"\s*,\s*needle:\s*"([^"]+)"', db)

disp = {}
for n, mod, nd in entries:
    d = display_name(n)
    disp.setdefault(d, []).append((n, mod, nd))

failing = set(l.strip() for l in open('failing_now2.txt', encoding='utf-8') if l.strip())

DLL_DIRS = [
    r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64',
    r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64',
]
def dll_path(name):
    for d in DLL_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p

def rx_of(needle):
    out = []
    for t in needle.split():
        if t in ('?', '??'):
            out.append(b'..')
        else:
            out.append(re.escape(bytes([int(t, 16)])))
    return re.compile(b''.join(out))

cache = {}
print('parsed %d entries' % len(entries))
print('UNMAPPED:', sorted(failing - set(disp.keys())))
print()
for d in sorted(failing):
    if d not in disp:
        continue
    for raw, mod, needle in disp[d]:
        path = dll_path(mod)
        if not path:
            print('%s (raw=%s)|%s: NO_DLL' % (d, raw, mod))
            continue
        if mod not in cache:
            cache[mod] = open(path, 'rb').read()
        try:
            n = len(rx_of(needle).findall(cache[mod]))
        except Exception as e:
            n = 'ERR:%s' % e
        print('%s (raw=%s)|%s: n=%s' % (d, raw, mod, n))
