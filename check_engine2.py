import json

with open('target/release/include/Patterns/patterns_dedup.json', encoding='utf-8') as f:
    data = json.load(f)

for p in data.get('patterns', []):
    name = p['name'].lower()
    if any(k in name for k in ['matchmaking', 'session', 'steam', 'party', 'setting', 'kick', 'launch']):
        print(f"{p['name']}: module={p['module']} rva={p.get('rva','?')}")

print("\n=== Check engine2.dll patterns ===")
engine2_count = sum(1 for p in data.get('patterns', []) if p['module'] == 'engine2.dll')
print(f"engine2.dll patterns in dump: {engine2_count}")
