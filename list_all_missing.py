import json
import re

with open('target/release/include/Patterns/patterns_dedup.json', encoding='utf-8') as f:
    data = json.load(f)

found = set(p['name'] for p in data.get('patterns', []))

# Build found map with RVAs
found_map = {}
for p in data.get('patterns', []):
    found_map[p['name']] = {'rva': p.get('rva', 0), 'module': p['module']}

with open('src/patterns/database.rs', encoding='utf-8') as f:
    content = f.read()

# Extract all patterns with their full info
pattern_blocks = re.findall(
    r'Pattern \{ name: "([^"]+)",\s*module: "([^"]+)",\s*needle: "([^"]+)"',
    content
)

def strip_prefix(name):
    parts = name.split('_')
    return parts[-1] if len(parts) > 1 else name

found_stripped = set(strip_prefix(n) for n in found)

missing = []
for name, mod, needle in pattern_blocks:
    if name in found:
        continue
    stripped = strip_prefix(name)
    if stripped in found_stripped or stripped in found:
        continue
    # Get old RVA from dump if available
    old_rva = found_map.get(name, {}).get('rva', 'N/A')
    missing.append({'name': name, 'module': mod, 'needle_old': needle[:60], 'old_rva': old_rva})

# Sort by module
missing.sort(key=lambda x: (x['module'], x['name']))

for i, m in enumerate(missing):
    print(f"{i+1}. [{m['module']}] {m['name']} (old_rva: {m['old_rva']})")

print(f"\nTotal: {len(missing)} patterns to find")
