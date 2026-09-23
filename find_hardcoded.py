import re

with open('src/patterns/database.rs', encoding='utf-8') as f:
    content = f.read()

needles = re.findall(r'needle: "([^"]+)"', content)
names = re.findall(r'name:"([^"]+)"', content)

# Find patterns with hardcoded bytes (no ?? wildcards) - these likely break across builds
hardcoded = []
for name, needle in zip(names, needles):
    if '?' not in needle and len(needle) > 40:
        hardcoded.append(name)

print(f"Patterns with hardcoded bytes (no wildcards): {len(hardcoded)}")
for h in hardcoded:
    print(f"  {h}")
