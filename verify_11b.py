import re, os

CLIENT = r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll'
data = open(CLIENT, 'rb').read()

needles = {
"Mercy_WeaponGetEntityIndex": "E8 ? ? ? ? 44 8B 85 A0 01 00 00 48 8D 15 ? ? ? ? 4C 8B CF 48 8D 4D 28",
"DrawCrosshair": "48 89 5C 24 ? 57 48 83 EC ? 48 8B D9 E8 ? ? ? ? 48 85 C0",
"new_render_crosshair": "48 8B C4 4C 89 40 18 48 89 50 10 48 89 48 08 55 53 56 57 41 56 48 8D A8",
"old_set_shader_Mercy": "E8 ? ? ? ? 49 8B 06 48 8D 4D D0",
"prediction_player_new": "48 8B 47 38 48 8D 0D ? ? ? ? 48 89 05 ? ? ? ? 48 8D 15 ? ? ? ? 83 FD 03",
"prediction_process_movement_new": "48 8B C4 53 55 56 57 41 54 41 55 41 56 41 57 48 81 EC B8 00 00 00",
"OnAddEntity_tight": "48 89 74 24 10 57 48 83 EC 20 41 B9 FF 7F 00 00 41 8B C0 41 23 C1 48 8B F2 41 83 F8 FF 48 8B F9 44 0F 45 C8 41 81 F9 00 40 00 00 73 0D FF 81 20",
"knife_swing": "48 83 EC 28 BA 01 00 00 00 E8 ? ? ? ? 33 C0 48 83 C4 28 C3",
"update_glow_scene": "48 89 5C 24 10 48 89 6C 24 18 48 89 7C 24 20 41 56 48 81 EC ? ? ? ? 48 8B EA 48 8B F9 E8",
"base_fire_guns_1": "48 8B 06 45 33 C0 33 D2 48 8B CE 0F 28 F8 FF 90 F8 0C 00 00 44 8B 45 ? 48 8D 55 ? 49 8B CE 0F 28 F0 E8 ? ? ? ?",
"base_fire_guns_2": "49 8B 0F 45 33 C0 33 D2 44 0F 28 C0 4C 8B 89 F8 0C 00 00 49 8B CF 41 FF D1 44 8B 45 ? 48 8D 55 ?",
"game_event_get_pawn": "48 8D 05 ? ? ? ? 4D 8B F8 48 89 01",
"mm_GetLocalController": "48 83 EC ? 83 F9 ? 75 ? 48 8B 0D ? ? ? ? 48 8D 54 24 ? ? ? ? FF 90 ? ? ? ? ? ? 48 63 C1 48 8D 0D ? ? ? ? ? ? ? ? 48 83 C4 ? C3 CC CC CC CC CC CC CC CC CC CC CC CC CC 48 83 EC 28 83 F9 FF 75 17 48 8B 0D 28 C4 BE 01",
"mm_GetSettingString": "40 53 48 83 EC 30 4C 8D 05 ? ? ? ? 48 8D 15 ? ? ? ? 48 8D 0D ? ? ? ? E8 ? ? ? ? 4C 8D 05 51 CA AE 00 48 8D 15 A2 92 FD FF 48 8D",
"mm_GetTournament": "48 89 5C 24 ? 57 48 83 EC ? 8B 05 ? ? ? ? 33 DB C1 E8 ? 41 8B F8 A8 ? 0F 84 ? ? ? ? 48 8B 05 51 CD 5B 01 48 8D 0D D2 6A 24 01 48 85 C0 48 0F",
"mm_IsFakePlayer": "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 03 0F 84 90 00 00 00 48 83 3D A2 F8 57 01 00 0F",
"mm_GetPlayerMoney": "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 ? 0F 84 90 00 00 00 48 83 3D A2 F8 57 01 00 0F 84 82 00",
"user_Tournament": "40 53 48 83 EC ? 8B 05 ? ? ? ? C1 E8 ? 49 63 D8 A8 ? 74 ? 48 8B 05 ? ? ? ? 48 8D 0D ? ? ? ? 48 85 C0 48 0F 45 C8 8B 41 ? ? ? A8 ? 74 ? 48 8B 49 ? 48 83 E1 ? 48 83 79 ? ? 76 ? ? ? ? ? ? 00 74 ? FF 15 ? ? ? ? 85 C0 75 ? 85 DB 78 ? 3B 1D ? ? ? ? 7D ? 48 8B 05 ? ? ? ? 48 8B 54 D8 ? 8B 42 ? C1 E8 ? A8 ? 74 ? 48 8B 42 ? 48 83 E0 ? 48 83 78 ? ? 76 ? ? ? ? 48 83 C4 ? 5B C3 48 8D 05 ? ? ? ? 48 83 C4 ? 5B C3 ? ? ? ? 48 89 5C 24",
"user_IsFakePlayer": "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 ? 0F 84 ? ? ? ? 48 83 3D ? ? ? ? 00 0F 84 ? ? ? ? 48 89 74 24 ? 48 8B CB 48 89 7C 24 ? FF 15 ? ? ? ? 48 8B 3D ? ? ? ? 33 DB",
"user_GetPlayerMoney": "48 89 5C 24 ? 55 48 83 EC ? 48 8B DA 48 8B E9 E8 ? ? ? ? 48 8B C8 E8 ? ? ? ? 83 F8 ? 0F 84 ? ? ? ? 48 83 3D ? ? ? ? 00 0F 84 ? ? ? ? 48 89 74 24 ? 48 8B CB 48 89 7C 24 ? FF 15 ? ? ? ? 48 8B 3D ? ? ? ? 33 C9",
"user_GetLocalController": "48 83 EC ? 83 F9 ? 75 ? 48 8B 0D ? ? ? ? 48 8D 54 24 ? ? ? ? FF 90 ? ? ? ? ? ? 48 63 C1 48 8D 0D ? ? ? ? ? ? ? ? 48 83 C4 ? C3",
"user_GetSettingString": "40 53 48 83 EC ? 48 8D 4C 24 ? E8 ? ? ? ? 48 8B 54 24 ? 48 8D 0D ? ? ? ? 48 8D 05 ? ? ? ? E8 ? ? ? ? 48 83 C4 ? 5B C3",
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
    rx = rx_of(needle)
    hits = rx.findall(data)
    addrs = [hex(m.start()) for m in rx.finditer(data)][:3]
    print(f'{name}: n={len(hits)} {addrs if hits else ""}')
