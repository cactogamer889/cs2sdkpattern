import re

data = open(r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll', 'rb').read()

needles = {
"user_IsFakePlayer": "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 ? 0F 84 ? ? ? ? 48 83 3D ? ? ? ? 00 0F 84 ? ? ? ? 48 89 74 24 ? 48 8B CB 48 89 7C 24 ? FF 15 ? ? ? ? 48 8B 3D ? ? ? ? 33 DB",
"user_GetPlayerMoney": "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 ? 0F 84 ? ? ? ? 48 83 3D ? ? ? ? 00 0F 84 ? ? ? ? 48 89 74 24 ? 48 8B CB 48 89 7C 24 ? FF 15 ? ? ? ? 48 8B 3D ? ? ? ? 33 C9",
"user_GetLocalController": "48 83 EC ? 83 F9 ? 75 ? 48 8B 0D ? ? ? ? 48 8D 54 24 ? ? ? ? FF 90 ? ? ? ? ? ? 48 63 C1 48 8D 0D ? ? ? ? ? ? ? ? 48 83 C4 ? C3",
"user_GetSettingString": "40 53 48 83 EC ? 48 8D 4C 24 ? E8 ? ? ? ? 48 8B 54 24 ? 48 8D 0D ? ? ? ? 48 8D 05 ? ? ? ? E8 ? ? ? ? 48 83 C4 ? 5B C3",
"v542_AnimGraph": "89 54 24 10 48 89 4C 24 08 55 57 41 54 41 55 41",
"v542_GlobalLight": "4C 8B DC 57 48 81 EC C0 00 00 00 48",
"v542_Spawner": "4C 8B DC 55 53 49 8D AB 68 FF FF FF",
"v542_TraceShape": "48 89 54 24 10 48 89 4C 24 08 55 53 56 57 41 54 41 56 41 57 48 8D AC 24 F0 DB FF FF",
}

def build(needle):
    parts = []
    for t in needle.split():
        if t == '?':
            parts.append(b'.')
        elif t == '??':
            parts.append(b'..')
        else:
            parts.append(re.escape(bytes([int(t, 16)])))
    return re.compile(b''.join(parts))

for name, needle in needles.items():
    hits = list(build(needle).finditer(data))
    print(f'{name}: n={len(hits)} {hex(hits[0].start()) if hits else ""}')
