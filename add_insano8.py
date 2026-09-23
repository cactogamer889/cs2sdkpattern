import re

# (name, module, hex_with_??_wildcards from Insano patterns.cpp)
P = [
    ("get_player_interp", "client.dll", "40534883EC20488BD9488B0D????????4883C108"),
    ("spread_seed_gen", "client.dll", "48895C2408574881ECF0000000F30F10"),
    ("trace_to_exit", "client.dll", "48895C240848896C2410488974241857415641574883EC40F20F1002"),
    ("get_viewmodel_offsets", "client.dll", "4055535641564157488BEC4883EC204D"),
    ("init_particle_path_buffer_alt", "client.dll", "48895C24??574883EC??8B41??488D79"),
    ("item_system", "client.dll", "4883EC28488B05????????4885C00F8581"),
    ("thirdperson_off_handler", "client.dll", "4883EC28488B0D????????488D5424??488B01FF90????????837C24??0075??488B05????????C6802902000000C780A806000000000000"),
    ("thirdperson_on_handler", "client.dll", "4883EC38488B0D????????488D5424??488B01FF90????????837C24??000F85????????4C8B05????????418B80500B0000"),
]

def hex_to_needle(h):
    out, i = [], 0
    while i < len(h):
        if h[i:i+2] == '??':
            out.append('?')
            i += 2
        else:
            out.append(h[i:i+2].upper())
            i += 2
    return ' '.join(out)

CLIENT = r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll'
data = open(CLIENT, 'rb').read()

def scan(needle):
    parts = []
    for t in needle.split():
        parts.append(b'.' if t == '?' else re.escape(bytes([int(t, 16)])))
    rx = re.compile(b''.join(parts))
    return len(rx.findall(data))

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

existing = set(re.findall(r'name:\s*"([^"]+)"', db))
added = []
for name, mod, hx in P:
    needle = hex_to_needle(hx)
    n = scan(needle)
    print(f'{name}: n={n}  {needle[:70]}')
    if n >= 1 and name not in existing:
        added.append((name, mod, needle))

if added:
    lines = ''.join(
        f'    Pattern {{ name: "{n}", module: "{m}", needle: "{nd}", resolve: NONE, extra_off: 0, prototype: "" }},\n'
        for n, m, nd in added
    )
    idx = db.rfind('];')
    db = db[:idx] + lines + db[idx:]
    with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
        f.write(db)
print(f"\ninserted {len(added)}")
