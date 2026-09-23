"""
Scan database.rs for patterns with hardcoded bytes that should use wildcards.
Hardcoded = hex bytes that aren't wildcards and aren't common instruction bytes.
"""
import re

with open('src/patterns/database.rs', encoding='utf-8') as f:
    content = f.read()

# Find all needles
needles = re.findall(r'needle:\s*"([^"]+)"', content)
names = re.findall(r'name:\s*"([^"]+)"', content)

print(f"Total patterns: {len(needles)}")

# Check each needle for potentially hardcoded bytes
suspicious = []
for i, (name, needle) in enumerate(zip(names, needles)):
    # Check if needle has specific address-like patterns
    # (consecutive non-wildcard bytes that look like absolute addresses)
    has_4_consecutive = re.search(r'(?<!\?)(\w{2}) (?<!\?)(\w{2}) (?<!\?)(\w{2}) (?<!\?)(\w{2})', needle)
    if has_4_consecutive:
        suspicious.append((name, needle[:80]))

print(f"\nPatterns with 4+ consecutive non-wildcard bytes (possible hardcoded): {len(suspicious)}")
for name, needle in suspicious[:20]:
    print(f"  {name}: {needle}...")
