import re, subprocess

t = subprocess.run(
    ['git', 'show', '82ba72b:src/site/template.html'],
    capture_output=True, text=True, encoding='utf-8', errors='replace').stdout

for pat, label in [
    (r'<img[^>]{0,400}>', 'IMG TAG'),
    (r'<link[^>]*(icon|apple-touch)[^>]*>', 'FAVICON LINK'),
    (r'data:image/[a-z+]+;base64,[A-Za-z0-9+/=]{0,60}', 'DATA URI (trunc)'),
    (r'["\'][^"\']+\.(?:png|svg|ico|webp)["\']', 'FILE REF'),
    (r'logo', 'LOGO KW'),
]:
    hits = re.findall(pat, t, re.I)
    print(f'== {label}: {len(hits)}')
    for h in hits[:6]:
        print('   ', h[:200])

# also: any file refs in git history
r = subprocess.run(['git', 'ls-tree', '-r', '7291792', '--name-only'],
                   capture_output=True, text=True).stdout
assets = [l for l in r.splitlines() if re.search(r'\.(png|svg|ico|webp)$', l, re.I)]
print('== ASSETS in 7291792:', assets[:10])
