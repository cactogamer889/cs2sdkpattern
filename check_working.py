import re
import json

# Patterns friend needs
friend_needs = [
    "add_entity", "base_fire_guns_get_inaccuracy", "base_fire_guns_get_inaccuracy_alt",
    "draw_legs", "dynamic_light_manager", "engine_client_cmd",
    "filesystem_close", "find_hud_element", "get_spread", "override_view",
    "post_network_data_received", "prediction_finish_move", "prediction_player",
    "prediction_process_movement", "prediction_setup_move", "remove_entity",
    "render_crosshair", "render_decals", "render_view", "set_shader_param",
    "simulation_player", "trace_bullet_update", "trace_ray",
    "update_fov_sensitivity", "weapon_get_entity_index", "weapon_update_skin",
    "cubemap_fog_render_data", "cubemap_fog_sky_material_access", "thirdperson_update"
]

# Check dump for found patterns
with open('target/release/include/Patterns/patterns_dedup.json', encoding='utf-8') as f:
    data = json.load(f)

found_names = set(p['name'] for p in data.get('patterns', []))

# Check database
with open('src/patterns/database.rs', encoding='utf-8') as f:
    content = f.read()

db_names = set(re.findall(r'name:\s*"([^"]+)"', content))

def strip_prefix(name):
    parts = name.split('_')
    return parts[-1] if len(parts) > 1 else name

found_stripped = set(strip_prefix(n) for n in found_names)

# Also check the dump's patterns.json (full names)
with open('target/release/include/Patterns/patterns.json', encoding='utf-8') as f:
    full_data = json.load(f)

full_found = set()
for p in full_data.get('patterns', []):
    full_found.add(p['name'])

print("=== FRIEND'S PATTERNS - STATUS ===\n")
print(f"{'Name':<35} {'In DB?':<8} {'In Dump?':<10} {'Status'}")
print("-" * 80)

working = []
broken = []
missing_from_db = []

for name in friend_needs:
    in_db = any(name.lower() in dn.lower() for dn in db_names)
    in_dump = name in found_names or name in full_found or strip_prefix(name) in found_stripped or strip_prefix(name) in found_names
    
    if not in_db:
        status = "NOT IN DB"
        missing_from_db.append(name)
    elif in_dump:
        status = "WORKING"
        working.append(name)
    else:
        status = "BROKEN (not in dump)"
        broken.append(name)
    
    print(f"{name:<35} {'YES' if in_db else 'NO':<8} {'YES' if in_dump else 'NO':<10} {status}")

print(f"\nTotal: {len(friend_needs)}")
print(f"WORKING: {len(working)}")
print(f"BROKEN: {len(broken)}")
print(f"NOT IN DB: {len(missing_from_db)}")

if broken:
    print(f"\n=== BROKEN PATTERNS (need new needles) ===")
    for name in broken:
        print(f"  {name}")

if missing_from_db:
    print(f"\n=== NOT IN DATABASE (need to add) ===")
    for name in missing_from_db:
        print(f"  {name}")
