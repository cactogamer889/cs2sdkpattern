import re

src = r"D:\projetos\abandonados\cheats\CHEATS\RAGE\sources\CS2\insano's internal\insano's internal\insano's internal\Insano's-cs2\project\entry.cpp"
txt = open(src, encoding='utf-8', errors='replace').read()
insano = sorted(set(re.findall(r'patterns::([A-Za-z_0-9]+)', txt)))

db = open('src/patterns/database.rs', encoding='utf-8').read()
names = set(re.findall(r'name:\s*"([^"]+)"', db))
# display-name mapping (class prefix strip like Rust display_name)
def disp(raw):
    if '::' in raw: return raw[raw.rfind('::')+2:]
    if raw.startswith(('m_','g_','C_')) or raw.startswith('dw') or raw.endswith('_t'): return raw
    parts = [p for p in raw.split('_') if p]
    if len(parts) > 1 and parts[0][:1] in 'CI' and len(parts[0])>1 and parts[0][1].isupper():
        rest = '_'.join(parts[1:])
        if rest[:1].isupper(): return rest
    return raw
disp_map = {}
for n in names:
    disp_map.setdefault(disp(n), []).append(n)

have, miss = [], []
for p in insano:
    if p in names or p in disp_map:
        have.append(p)
    else:
        miss.append(p)

print(f"Insano total: {len(insano)} | TEMOS: {len(have)} | FALTAM: {len(miss)}")
print("\nFALTANDO:")
print(', '.join(miss))
