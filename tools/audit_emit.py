"""Full-parse database.rs blocks (comment-tolerant) -> audit_groups.json v2
plus suspicious-name classification."""
import re, json, collections, struct

DB = 'src/patterns/database.rs'
src = open(DB, encoding='utf-8').read()
arr_m = re.search(r'pub static CS2_PATTERNS: &\[Pattern\] = &\[', src)
rest = src[arr_m.end():]
body = rest[:re.search(r'\n\];', rest).start()]
blocks = re.findall(r'\n    Pattern \{.*?\n    \},[^\n]*', body, re.S)
print('blocks', len(blocks))

rows = []
for b in blocks:
    g = lambda p, d='': (re.search(p, b).group(1) if re.search(p, b) else d)
    rows.append({
        'name': g(r'name: "([^"]+)"'),
        'module': g(r'module: "([^"]+)"'),
        'needle': g(r'needle: "([^"]+)"'),
        'resolve': g(r'resolve: ([A-Za-z_]+)'),
        'evidence': (re.search(r'\},\s*//(.*)$', b).group(1).strip() if re.search(r'\},\s*//(.*)$', b) else ''),
    })
assert all(r['name'] and r['needle'] for r in rows), [r for r in rows if not (r['name'] and r['needle'])]

# --- offline scan (client.dll only) ---
DLL = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll"
data = open(DLL, 'rb').read()
e = struct.unpack_from('<I', data, 0x3C)[0]
nsec = struct.unpack_from('<H', data, e + 6)[0]
opt = struct.unpack_from('<H', data, e + 20)[0]
so = e + 24 + opt
secs = []
for i in range(nsec):
    o = so + i * 40
    vsize, va, rsize, raw = struct.unpack_from('<IIII', data, o + 8)
    secs.append((va, vsize, raw, rsize))

def off2rva(off):
    for va, vsize, raw, rsize in secs:
        if raw <= off < raw + rsize:
            return va + (off - raw)
    return None

def scan(needle):
    toks = [None if '?' in t else int(t, 16) for t in needle.split()]
    run = 0
    for t in toks:
        if t is None:
            break
        run += 1
    prefix = bytes(toks[:run])
    if not prefix:
        return []
    hits = []
    for va, vsize, raw, rsize in secs:
        buf = data[raw:raw + rsize]
        i = 0
        while True:
            j = buf.find(prefix, i)
            if j < 0:
                break
            i = j + 1
            if all(t is None or buf[j + k] == t for k, t in enumerate(toks)):
                r = off2rva(raw + j)
                if r is not None:
                    hits.append(r)
    return hits

for r in rows:
    if r['module'] == 'client.dll':
        h = scan(r['needle'])
        r['n'] = len(h)
        r['rva'] = h[0] if len(h) == 1 else None
    else:
        r['n'] = None
        r['rva'] = None

# --- categories ---
byname = collections.defaultdict(list)
for i, r in enumerate(rows):
    byname[r['name']].append(i)
dupnames = {n: [rows[i]['needle'] for i in ix] for n, ix in byname.items() if len(set(rows[i]['needle'] for i in ix)) > 1}

bynd = collections.defaultdict(set)
for r in rows:
    bynd[r['needle']].add(r['name'])
same_needle = {k: sorted(v) for k, v in bynd.items() if len(v) > 1}

groups = collections.defaultdict(list)
for r in rows:
    if r['n'] == 1:
        groups[r['rva']].append(r['name'])
coll = {hex(k): v for k, v in groups.items() if len(v) > 1}

JUNK = re.compile(r'(sub_[0-9A-Fa-f]+|_legacy|_old|_v2$|_v2_|_alt$|_alt_|_raw$|_tmp|_temp|^temp|^test|^asdf|^foo|^bar|^unknown|^misc$|_unknown|TODO|xxx|placeholder|handle_[a-z]|_handler$|_writer$|write_|ptr_|pointer|get_ptr|some_|stuff|thing)', re.I)
SNAKE = re.compile(r'^[a-z][a-z0-9]*(_[a-z0-9]+)+$')
junk = []
for r in rows:
    nm = r['name']
    reasons = []
    if JUNK.search(nm):
        reasons.append('junk-pattern')
    if len(nm) < 4:
        reasons.append('too-short')
    if nm.lower() != nm and SNAKE.match(nm):
        pass  # camel ok
    if SNAKE.match(nm) and any(c.isupper() for c in nm):
        pass
    if reasons:
        junk.append({'name': nm, 'reasons': reasons, 'n': r['n'], 'rva': r['rva'], 'needle': r['needle']})

# lowercase snake names (candidate primary quality issues)
lower_snake = [r['name'] for r in rows if SNAKE.match(r['name'])]

out = {
    'rows': rows,
    'dupnames': {n: v for n, v in dupnames.items()},
    'same_needle': same_needle,
    'rva_collisions': coll,
    'junk': junk,
    'lower_snake': sorted(set(lower_snake)),
}
json.dump(out, open('tools/audit_groups_v2.json', 'w', encoding='utf-8', newline='\n'), indent=1)
print('dupnames', len(dupnames), sorted(dupnames))
print('same_needle', len(same_needle))
print('rva_collisions', len(coll))
print('junk', len(junk))
print('lower_snake', len(set(lower_snake)))
for j in junk:
    print('  junk:', j['name'], j['reasons'])
