import re, subprocess, os

t = subprocess.run(['git', 'show', '82ba72b:src/site/template.html'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace').stdout

for m in re.finditer(r'logo', t, re.I):
    s = max(0, m.start()-250)
    print('---', re.sub(r'\s+', ' ', t[s:m.end()+250])[:520])

print('\n== icon refs:')
for m in re.finditer(r'[^"\']*icon\.(?:ico|svg|png)[^"\']*', t):
    print('   ', m.group(0)[:150])

print('\n== assets/icon.ico exists in worktree:', os.path.exists('site/public/assets/icon.ico'))
r = subprocess.run(['git', 'show', '7291792:assets/icon.ico'], capture_output=True).stdout
print('== icon.ico blob size:', len(r))

# current template logo mentions
c = open(r'src/site/template.html', encoding='utf-8', errors='replace').read()
print('\n== CURRENT template: cactus occurrences:', len(re.findall(r'cactus', c, re.I)))
for m in list(re.finditer(r'cactus', c, re.I))[:5]:
    s = max(0, m.start()-120)
    print('   ', re.sub(r'\s+', ' ', c[s:m.end()+120])[:260])
