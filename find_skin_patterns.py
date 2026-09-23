import json

with open('target/release/include/Patterns/patterns.json', encoding='utf-8') as f:
    data = json.load(f)

for p in data.get('patterns', []):
    name = p['name'].lower()
    if any(k in name for k in ['regenerate', 'weapon_skin', 'legacy', 'build_legacy', 'weapon_update', 'weapon_get']):
        print(f"{p['name']}: {p['pattern'][:100]} module={p['module']}")

print("\n=== ALSO CHECK 946-MATCH ISSUE ===")
# Check what RegenerateWeaponSkin actually matched
for p in data.get('patterns', []):
    if 'RegenerateWeaponSkin' in p['name']:
        print(f"{p['name']}: pattern={p['pattern'][:100]} bytes={str(p.get('bytes',''))[:60]} module={p['module']}")
