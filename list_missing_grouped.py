import re

with open('src/patterns/database.rs', encoding='utf-8') as f:
    content = f.read()

with open('target/release/include/Patterns/patterns_dedup.json', encoding='utf-8') as f:
    import json
    data = json.load(f)

found_names = set(p['name'] for p in data.get('patterns', []))

# Extract all patterns
pattern_blocks = re.findall(
    r'Pattern \{ name: "([^"]+)",\s*module: "([^"]+)",\s*needle: "([^"]+)"',
    content
)

def strip_prefix(name):
    parts = name.split('_')
    return parts[-1] if len(parts) > 1 else name

found_stripped = set(strip_prefix(n) for n in found_names)

# Also check if the dump has the pattern under a different name
found_modules = {}
for p in data.get('patterns', []):
    found_modules[p['name']] = p['module']

missing = []
for name, mod, needle in pattern_blocks:
    if name in found_names:
        continue
    stripped = strip_prefix(name)
    if stripped in found_stripped or stripped in found_names:
        continue
    missing.append({'name': name, 'module': mod, 'needle': needle})

# Group by module
by_module = {}
for m in missing:
    by_module.setdefault(m['module'], []).append(m)

print("=== PATTERNS TO FIND ===")
for mod in sorted(by_module.keys()):
    patterns = by_module[mod]
    print(f"\n--- {mod} ({len(patterns)} patterns) ---")
    for p in patterns:
        print(f"  {p['name']}: needle={p['needle'][:80]}...")
