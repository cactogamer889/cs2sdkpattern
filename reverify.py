import re

data = open(r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll', 'rb').read()

needles = {
"RegenerateWeaponSkin_v2": "48 83 EC 58 80 64 24 38 F8 48 8D 05 70 D1 78 00",
"SpectatorInput": "40 55 53 48 8D AC 24 78 FF FF FF 48 81 EC 88 01 00 00 8B 15 A8 87 D2 01",
"find_hud_element": "48 89 5C 24 10 57 48 83 EC 60 48 8B 1D 57 63 75",
"trace_bullet_update": "48 89 5C 24 10 48 89 74 24 18 55 57 41 54 41 56 41 57 48 8B EC 48 83 EC 30 48 8D 05 20 26 38 01",
"mm_GetLocalController": "48 83 EC ? 83 F9 ? 75 ? 48 8B 0D ? ? ? ? 48 8D 54 24 ? ? ? ? FF 90 ? ? ? ? ? ? 48 63 C1 48 8D 0D ? ? ? ? ? ? ? ? 48 83 C4 ? C3 CC CC CC CC CC CC CC CC CC CC CC CC CC 48 83 EC 28 83 F9 FF 75 17 48 8B 0D 28 C4 BE 01",
"mm_GetSettingString": "40 53 48 83 EC 30 4C 8D 05 ? ? ? ? 48 8D 15 ? ? ? ? 48 8D 0D ? ? ? ? E8 ? ? ? ? 4C 8D 05 51 CA AE 00 48 8D 15 A2 92 FD FF 48 8D",
"mm_GetTournament": "48 89 5C 24 ? 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? 41 8B F8 A8 ? 0F 84 ? ? ? ? 48 8B 05 51 CD 5B 01 48 8D 0D D2 6A 24 01 48 85 C0 48 0F",
"mm_IsFakePlayer": "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 03 0F 84 90 00 00 00 48 83 3D A2 F8 57 01 00 0F",
"mm_GetPlayerMoney": "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 ? 0F 84 90 00 00 00 48 83 3D A2 F8 57 01 00 0F 84 82 00",
"user_Tournament": "40 53 48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? 49 63 D8 A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D ? ? ? ? 48 85 C0 48 0F 45 C8 8B 41 ? ? ? A8 ? 74 ? 48 8B 49 ? 48 83 E1 ? 48 83 79 ? ? 76 ? ? ? ? ? ? 00 74 ? FF 15 ? ? ? ? 85 C0 75 ? 85 DB 78 ? 3B 1D ? ? ? ? 7D ? 48 8B 05 ? ? ? ? 48 8B 54 D8 ? 8B 42 ? C1 E8 ? A8 ? 74 ? 48 8B 42 ? 48 83 E0 ? 48 83 78 ? ? 76 ? ? ? ? 48 83 C4 ? 5B C3 48 8D 05 ? ? ? ? 48 83 C4 ? 5B C3 ? ? ? ? 48 89 5C 24",
"knife_swing": "48 83 EC 28 BA 01 00 00 00 E8 ? ? ? ? 33 C0 48 83 C4 28 C3",
"update_glow_scene": "48 89 5C 24 10 48 89 6C 24 18 48 89 7C 24 20 41 56 48 81 EC ? ? ? ? 48 8B EA 48 8B F9 E8",
"base_fire_guns_1": "48 8B 06 45 33 C0 33 D2 48 8B CE 0F 28 F8 FF 90 F8 0C 00 00 44 8B 45 ? 48 8D 55 ? 49 8B CE 0F 28 F0 E8 ? ? ? ?",
"base_fire_guns_2": "49 8B 0F 45 33 C0 33 D2 44 0F 28 C0 4C 8B 89 F8 0C 00 00 49 8B CF 41 FF D1 44 8B 45 ? 48 8D 55 ?",
"game_event_get_pawn": "48 8D 05 ? ? ? ? 4D 8B F8 48 89 01",
"Mercy_WeaponGetEntityIndex": "E8 ? ? ? ? 44 8B 85 A0 01 00 00 48 8D 15 ? ? ? ? 4C 8B CF 48 8D 4D 28",
"set_shader_Mercy": "E8 ? ? ? ? 49 8B 06 48 8D 4D D0",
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
    rx = build(needle)
    hits = list(rx.finditer(data))
    print(f'{name}: n={len(hits)} {hex(hits[0].start()) if hits else ""}')
