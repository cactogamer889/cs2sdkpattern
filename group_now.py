import re

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

with open('failing_now.txt', encoding='utf-8') as f:
    failing = set(l.strip() for l in f if l.strip())

entries = re.findall(r'name:\s*"([^"]+)",\s*module:\s*"([^"]+)"', db)
mods = {}
for n, m in entries:
    if n in failing:
        mods.setdefault(m, []).append(n)

for mod in sorted(mods):
    print(f"\n{mod} ({len(mods[mod])}):")
    for n in sorted(mods[mod]):
        print(f"  {n}")
