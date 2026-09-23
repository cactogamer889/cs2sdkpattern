import re
import json

with open('dump_final.txt', encoding='utf-8') as f:
    log = f.read()

with open('target/release/include/Patterns/patterns_dedup.json', encoding='utf-8') as f:
    data = json.load(f)

found = set(p['name'] for p in data.get('patterns', []))

with open('src/patterns/database.rs', encoding='utf-8') as f:
    content = f.read()

db_names = set(re.findall(r'name:\s*"([^"]+)"', content))

def strip_prefix(name):
    parts = name.split('_')
    return parts[-1] if len(parts) > 1 else name

found_stripped = set(strip_prefix(n) for n in found)

missing = []
for name in sorted(db_names):
    if name in found:
        continue
    stripped = strip_prefix(name)
    if stripped in found_stripped or stripped in found:
        continue
    mod_match = re.search(r'name:\s*"' + re.escape(name) + r'".*?module:\s*"([^"]+)"', content, re.DOTALL)
    mod = mod_match.group(1) if mod_match else 'unknown'
    missing.append((name, mod))

by_module = {}
for name, mod in missing:
    by_module.setdefault(mod, []).append(name)

for mod in sorted(by_module.keys()):
    print(f"{mod} ({len(by_module[mod])}): {', '.join(sorted(by_module[mod]))}")

print(f"\nTotal: {len(missing)} patterns still failing")
print(f"\nDLLs to open:")
for mod in sorted(by_module.keys()):
    print(f"  {mod}")
