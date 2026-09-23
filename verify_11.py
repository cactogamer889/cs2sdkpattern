import re, os

CLIENT = r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll'
data = open(CLIENT, 'rb').read()
print('client.dll md5-size:', len(data))

needles = {
"AnimGraphRebuild": "89 54 24 10 48 89 4C 24 08 55 57 41 54 41 55 41",
"GlobalLightUpdateState": "4C 8B DC 57 48 81 EC C0 00 00 00 48",
"RegenerateWeaponSkin_v2": "48 83 EC 58 80 64 24 38 F8 48 8D 05 70 D1 78 00",
"Spawner_PerTickOrchestrator": "4C 8B DC 55 53 49 8D AB 68 FF FF FF",
"SpectatorInput": "40 55 53 48 8D AC 24 78 FF FF FF 48 81 EC 88 01 00 00 8B 15 A8 87 D2 01",
"TraceShape": "48 89 54 24 10 48 89 4C 24 08 55 53 56 57 41 54 41 56 41 57 48 8D AC 24 F0 DB FF FF",
"WeaponGetEntityIndex": "40 55 41 56 48 83 EC 48 4C 8B F2 83 F9 06 0F 87 8B 02 00 00",
"find_hud_element": "48 89 5C 24 10 57 48 83 EC 60 48 8B 1D 57 63 75",
"render_crosshair": "48 8B C4 4C 89 40 18 48 89 50 10 48 89 48 08 55 53 56 57 41 56 48 8D A8",
"set_shader_param": "48 89 5C 24 18 48 89 4C 24 08 55 56 57 41 54 41 55 41 56 41 57 48 8D AC 24 50 E1 FF",
"trace_bullet_update": "48 89 5C 24 10 48 89 74 24 18 55 57 41 54 41 56 41 57 48 8B EC 48 83 EC 30 48 8D 05 20 26 38 01",
}

def rx_of(needle):
    out = []
    for t in needle.split():
        if t in ('?', '??'):
            out.append(b'..')
        else:
            out.append(re.escape(bytes([int(t, 16)])))
    return re.compile(b''.join(out))

for name, needle in needles.items():
    n = len(rx_of(needle).findall(data))
    print(f'{name}: n={n}')
