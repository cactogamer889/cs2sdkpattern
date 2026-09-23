import re
import json

# Get all failing patterns from dump
with open('dump_all.txt', encoding='utf-8') as f:
    log = f.read()

# Extract failing pattern names
failures = set()
for m in re.finditer(r'outdated pattern:\s+(\w+)', log):
    failures.add(m.group(1))

# Remove bad pattern errors (token issues)
failures.discard('bad pattern')

# Get DB patterns
with open('src/patterns/database.rs', encoding='utf-8') as f:
    content = f.read()

db_names = set(re.findall(r'name:\s*"([^"]+)"', content))

# Get dump found patterns
with open('target/release/include/Patterns/patterns_dedup.json', encoding='utf-8') as f:
    data = json.load(f)

found = set(p['name'] for p in data.get('patterns', []))

def strip_prefix(name):
    parts = name.split('_')
    return parts[-1] if len(parts) > 1 else name

found_stripped = set(strip_prefix(n) for n in found)

# Find ALL missing patterns
missing = []
for name in sorted(db_names):
    if name in found:
        continue
    stripped = strip_prefix(name)
    if stripped in found_stripped or stripped in found:
        continue
    # Get module
    mod_match = re.search(r'name:\s*"' + re.escape(name) + r'".*?module:\s*"([^"]+)"', content, re.DOTALL)
    mod = mod_match.group(1) if mod_match else 'unknown'
    # Get needle
    needle_match = re.search(r'name:\s*"' + re.escape(name) + r'".*?needle:\s*"([^"]+)"', content, re.DOTALL)
    needle = needle_match.group(1) if needle_match else ''
    missing.append({'name': name, 'module': mod, 'needle': needle[:60]})

# Group by module
by_module = {}
for m in missing:
    by_module.setdefault(m['module'], []).append(m)

print(f"TOTAL MISSING: {len(missing)}")
for mod in sorted(by_module.keys()):
    patterns = by_module[mod]
    print(f"\n{mod} ({len(patterns)}):")
    for p in patterns:
        print(f"  {p['name']}: {p['needle']}...")
