import re, subprocess

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

m = re.search(r'name:\s*"prediction_player"\s*,\s*module:\s*"([^"]+)"\s*,\s*needle:\s*"([^"]+)"', db)
print('module:', m.group(1))
print('needle:', m.group(2))

CLIENT = r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll'
data = open(CLIENT, 'rb').read()

def rx_of(needle):
    out = []
    for t in needle.split():
        if t in ('?', '??'):
            out.append(b'..')
        else:
            out.append(re.escape(bytes([int(t, 16)])))
    return re.compile(b''.join(out))

n = len(rx_of(m.group(2)).findall(data))
print('raw n =', n)

# Also verify DrawCrosshair DB needle
m2 = re.search(r'name:\s*"DrawCrosshair"\s*,\s*module:\s*"([^"]+)"\s*,\s*needle:\s*"([^"]+)"', db)
n2 = len(rx_of(m2.group(2)).findall(data))
print('DrawCrosshair raw n =', n2, '| needle:', m2.group(2)[:70])
