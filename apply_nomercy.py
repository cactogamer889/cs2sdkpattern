import re

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

# 1. Add RIPREL_14 constant
if "RIPREL_14" not in db:
    db = db.replace(
        'const RIPREL_17: ResolveKind = ResolveKind::RipRel { rel_off: 17 };',
        'const RIPREL_17: ResolveKind = ResolveKind::RipRel { rel_off: 17 };\nconst RIPREL_14: ResolveKind = ResolveKind::RipRel { rel_off: 14 };'
    )
    print("1. Added RIPREL_14 const")

# 2. prediction_player: correct needle (pawn global write in DoMovement) + RIPREL_14
pat = re.compile(r'(name:\s*"prediction_player"[^\n]*?needle:\s*")([^"]+)(")')
if pat.search(db):
    db = pat.sub(lambda m: m.group(1) + "48 8B 47 38 48 8D 0D ? ? ? ? 48 89 05 ? ? ? ? 48 8D 15 ? ? ? ? 83 FD 03" + m.group(3), db, count=1)
    print("2a. prediction_player needle updated")
pat = re.compile(r'(name:\s*"prediction_player"[^\n]*?resolve:\s*)[A-Z0-9_]+')
if pat.search(db):
    db = pat.sub(lambda m: m.group(1) + "RIPREL_14", db, count=1)
    print("2b. prediction_player resolve -> RIPREL_14")

# 3. prediction_process_movement: DoMovement-equivalent caller (raw)
pat = re.compile(r'(name:\s*"prediction_process_movement"[^\n]*?needle:\s*")([^"]+)(")')
if pat.search(db):
    db = pat.sub(lambda m: m.group(1) + "48 8B C4 53 55 56 57 41 54 41 55 41 56 41 57 48 81 EC B8 00 00 00" + m.group(3), db, count=1)
    print("3. prediction_process_movement needle updated")

# 4. WeaponGetEntityIndex: Mercy needle -> sub(weapon, &index); delete lowercase dupe
pat = re.compile(r'(name:\s*"WeaponGetEntityIndex"[^\n]*?needle:\s*")([^"]+)(")')
if pat.search(db):
    db = pat.sub(lambda m: m.group(1) + "E8 ? ? ? ? 44 8B 85 A0 01 00 00 48 8D 15 ? ? ? ? 4C 8B CF 48 8D 4D 28" + m.group(3), db, count=1)
    print("4a. WeaponGetEntityIndex needle updated (Mercy)")
db, n = re.subn(r'\s*Pattern \{ name: "weapon_get_entity_index".*?\},\n', '\n', db, count=1, flags=re.S)
print(f"4b. weapon_get_entity_index dupe removed: {n}")

# 5. OnAddEntity: tighten with exact add_entity bytes (same function)
pat = re.compile(r'(name:\s*"OnAddEntity"[^\n]*?needle:\s*")([^"]+)(")')
if pat.search(db):
    db = pat.sub(lambda m: m.group(1) + "48 89 74 24 10 57 48 83 EC 20 41 B9 FF 7F 00 00 41 8B C0 41 23 C1 48 8B F2 41 83 F8 FF 48 8B F9 44 0F 45 C8 41 81 F9 00 40 00 00 73 0D FF 81 20" + m.group(3), db, count=1)
    print("5. OnAddEntity tightened (add_entity exact bytes)")

# 6. set_shader_param: Mercy E8 -> 0x16A3A0 (distinct from set_shader_param_i)
pat = re.compile(r'(name:\s*"set_shader_param"[^\n]*?needle:\s*")([^"]+)(")')
if pat.search(db):
    db = pat.sub(lambda m: m.group(1) + "E8 ? ? ? ? 49 8B 06 48 8D 4D D0" + m.group(3), db, count=1)
    print("6. set_shader_param needle updated (Mercy)")

# 7. Delete render_crosshair (identical to DrawCrosshair = dupe)
db, n = re.subn(r'\s*Pattern \{ name: "render_crosshair".*?\},\n', '\n', db, count=1)
print(f"7. render_crosshair dupe removed: {n}")

# 8-12. New patterns from No Mercy (insert before closing ];)
new_entries = '''    Pattern { name: "game_event_get_pawn", module: "client.dll", needle: "48 8D 05 ? ? ? ? 4D 8B F8 48 89 01", resolve: RIPREL_3, extra_off: 136, prototype: "" },
    Pattern { name: "base_fire_guns_get_inaccuracy", module: "client.dll", needle: "48 8B 06 45 33 C0 33 D2 48 8B CE 0F 28 F8 FF 90 F8 0C 00 00 44 8B 45 ? 48 8D 55 ? 49 8B CE 0F 28 F0 E8 ? ? ? ?", resolve: NONE, extra_off: 0, prototype: "" },
    Pattern { name: "base_fire_guns_get_inaccuracy_alt", module: "client.dll", needle: "49 8B 0F 45 33 C0 33 D2 44 0F 28 C0 4C 8B 89 F8 0C 00 00 49 8B CF 41 FF D1 44 8B 45 ? 48 8D 55 ?", resolve: NONE, extra_off: 0, prototype: "" },
    Pattern { name: "update_glow_scene", module: "client.dll", needle: "48 89 5C 24 10 48 89 6C 24 18 48 89 7C 24 20 41 56 48 81 EC ? ? ? ? 48 8B EA 48 8B F9 E8", resolve: NONE, extra_off: 0, prototype: "" },
    Pattern { name: "knife_swing_or_stab", module: "client.dll", needle: "48 83 EC 28 BA 01 00 00 00 E8 ? ? ? ? 33 C0 48 83 C4 28 C3", resolve: NONE, extra_off: 0, prototype: "" },
    Pattern { name: "draw_scene_object", module: "scenesystem.dll", needle: "48 8D 05 ? ? ? ? 48 89 07 48 8B 7C 24 48", resolve: RIPREL_3, extra_off: 8, prototype: "" },
'''
close_idx = db.rfind('];')
db = db[:close_idx] + new_entries + db[close_idx:]
print("8-12. Added 6 new No Mercy patterns")

with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)

print("\nDone")
