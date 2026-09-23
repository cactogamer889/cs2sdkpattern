import re

# Read the log to extract all failing patterns with module info
with open('dump_log.txt', encoding='utf-8') as f:
    lines = f.readlines()

failures = []
current_pattern = None
current_module = None

for line in lines:
    # Pattern name lines like:     ✗ AddNametagEntity                             pattern not found
    m = re.match(r'\s+✗\s+(\S+)\s+pattern not found', line)
    if m:
        failures.append(m.group(1))
        continue
    
    # Warning lines with outdated pattern
    m = re.search(r'outdated pattern:\s+(\w+)', line)
    if m:
        name = m.group(1)
        if name not in failures:
            failures.append(name)

# Also extract multi-match patterns
multimatches = []
for line in lines:
    m = re.match(r'\s+!\s+(\S+)\s+(\d+) matches', line)
    if m:
        multimatches.append((m.group(1), int(m.group(2))))

print(f"Total failures: {len(failures)}")
print(f"Multi-match: {len(multimatches)}")
for name, count in multimatches:
    print(f"  {name}: {count} matches")
