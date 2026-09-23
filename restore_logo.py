import subprocess, os

blob = subprocess.run(['git', 'show', '7291792:assets/icon.ico'],
                      capture_output=True).stdout
assert len(blob) == 63871, f'unexpected size {len(blob)}'
os.makedirs('site/public/assets', exist_ok=True)
with open('site/public/assets/icon.ico', 'wb') as f:
    f.write(blob)
# also keep a copy beside the template source for reference
os.makedirs('src/site/assets', exist_ok=True)
with open('src/site/assets/icon.ico', 'wb') as f:
    f.write(blob)
print(f'saved site/public/assets/icon.ico + src/site/assets/icon.ico ({len(blob)} bytes)')
