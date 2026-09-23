import re

with open('dump_log.txt', encoding='utf-8') as f:
    log = f.read()

# Extract failing pattern names
failures = set()
for m in re.finditer(r'outdated pattern: (\w+)', log):
    failures.add(m.group(1))

# Extract multi-match warnings
multimatches = set()
for m in re.finditer(r'! (\w+)\s+\d+ matches', log):
    multimatches.add(m.group(1))

print(f"=== FAILURES: {len(failures)} unique patterns ===")
for name in sorted(failures):
    print(f"  {name}")

print(f"\n=== MULTI-MATCH WARNINGS: {len(multimatches)} ===")
for name in sorted(multimatches):
    print(f"  {name}")
