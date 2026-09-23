import json
import re

with open('target/release/include/Patterns/patterns_dedup.json') as f:
    data = json.load(f)

found_names = set()
for p in data.get('patterns', []):
    found_names.add(p['name'])

# Now extract all pattern names from database.rs
with open('src/patterns/database.rs', encoding='utf-8') as f:
    content = f.read()

db_names = set(re.findall(r'name:\s*"([^"]+)"', content))

# The dumper strips class prefixes. e.g. "CBaseEntity_DispatchSpawn" -> "DispatchSpawn"
# So we need to check: for each DB name, does the dump have it OR its stripped version?
def strip_prefix(name):
    """Strip everything up to and including the last _ that has a capital letter after it"""
    # Find the last _ followed by an uppercase letter (class-method boundary)
    parts = name.split('_')
    if len(parts) > 1:
        # Return the last part (method name) or everything after the class
        return parts[-1]
    return name

# Build a map of stripped names in the dump
found_stripped = set()
for n in found_names:
    found_stripped.add(strip_prefix(n))

# Check each DB pattern
failures = []
aliases = []
for name in sorted(db_names):
    if name in found_names:
        continue  # Exact match
    stripped = strip_prefix(name)
    if stripped in found_names or stripped in found_stripped:
        aliases.append(name)
    else:
        failures.append(name)

print(f"Database patterns: {len(db_names)}")
print(f"Dump found: {len(found_names)}")
print(f"Exact matches: {len(db_names) - len(failures) - len(aliases)}")
print(f"Alias matches (prefix stripped): {len(aliases)}")
print(f"TRUE FAILURES: {len(failures)}")
print()
for name in sorted(failures):
    print(f"  FAIL: {name}")
