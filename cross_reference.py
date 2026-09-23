import re
import json

# What the friend needs (from scanner output)
friend_needs = {
    "add_entity": {"dll": "client.dll", "old_bytes": "488D05*????????48890733D2"},
    "base_fire_guns_get_inaccuracy": {"dll": "client.dll", "old_bytes": "488B064533C033D2488BCE0F28F8FF90D80C0000"},
    "base_fire_guns_get_inaccuracy_alt": {"dll": "client.dll", "old_bytes": "498B0F4533C033D2440F28C04C8B89D80C0000"},
    "cubemap_fog_render_data": {"dll": "client.dll", "old_bytes": "405556574881ECA0000000488BF9498BE8488B0D"},
    "cubemap_fog_sky_material_access": {"dll": "client.dll", "old_bytes": "488B0B4C8D05"},
    "draw_legs": {"dll": "client.dll", "old_bytes": "4055535641564157488DAC24"},
    "dynamic_light_manager": {"dll": "client.dll", "old_bytes": "488B0D*????????4885C97408488BD7E8"},
    "engine_client_cmd": {"dll": "engine2.dll", "old_bytes": "488BC448895808488968104889701857415641574881EC70010000"},
    "filesystem_close": {"dll": "filesystem_stdio.dll", "old_bytes": ">E8????????FFD34C8BA42498000000"},
    "find_hud_element": {"dll": "client.dll", "old_bytes": ">E8????????4885C0488D751C"},
    "get_spread": {"dll": "client.dll", "old_bytes": "4883EC??486391????????488B81????????0F297424??85D2"},
    "override_view": {"dll": "client.dll", "old_bytes": "40574883EC??488BFAE8????????BA"},
    "post_network_data_received": {"dll": "client.dll", "old_bytes": "48895C241048894C24085556574154415541564157488DAC24B0FCFFFF"},
    "prediction_finish_move": {"dll": "client.dll", "old_bytes": ">E8????????488B8398010000"},
    "prediction_player": {"dll": "client.dll", "old_bytes": "488B4338488905*????????4183FC03"},
    "prediction_process_movement": {"dll": "client.dll", "old_bytes": "8BC5498BD5488BCB>E8????????488B034C8BC5"},
    "prediction_setup_move": {"dll": "client.dll", "old_bytes": "D5488BCD458B4044>E8????????488B034C8BC5"},
    "remove_entity": {"dll": "client.dll", "old_bytes": "488D05*????????48890733D24088B798200000"},
    "render_crosshair": {"dll": "client.dll", "old_bytes": "488BC844887C2430>E8????????84C00F849B000000"},
    "render_decals": {"dll": "client.dll", "old_bytes": "B001488BD7498BCD>E8????????BAFFFFFFFF"},
    "render_view": {"dll": "client.dll", "old_bytes": "4C8BDC535556574881ECD8000000488D05"},
    "set_shader_param": {"dll": "client.dll", "old_bytes": ">E8????????0FB64325"},
    "simulation_player": {"dll": "client.dll", "old_bytes": "4C3905*????????410F94C6"},
    "thirdperson_update": {"dll": "client.dll", "old_bytes": "40555356574156488DAC24"},
    "trace_bullet_update": {"dll": "client.dll", "old_bytes": ">E8????????F3440F106574"},
    "trace_ray": {"dll": "client.dll", "old_bytes": "48895424??48894C24??5553565741564157488DAC24????????B8E8240000"},
    "update_fov_sensitivity": {"dll": "client.dll", "old_bytes": "48895C24??48896C24??48897424??574883EC20488BB9????????488BF1"},
    "weapon_get_entity_index": {"dll": "client.dll", "old_bytes": ">E8????????448B4500488D15????????4C8BCF488D4D28"},
    "weapon_update_skin": {"dll": "client.dll", "old_bytes": "4055534157488DAC2400FEFFFF4881EC00030000440FB6FA488BD9"},
}

# Check our database
with open('src/patterns/database.rs', encoding='utf-8') as f:
    content = f.read()

db_names = set(re.findall(r'name:\s*"([^"]+)"', content))

results = []
for name, info in friend_needs.items():
    # Find matching entry in DB
    found_in_db = False
    db_needle = ""
    db_module = ""
    for dn in db_names:
        if name.lower().replace('_', '') in dn.lower().replace('_', '') or dn.lower().replace('_', '') in name.lower().replace('_', ''):
            found_in_db = True
            # Extract needle from DB
            match = re.search(r'name:\s*"' + re.escape(dn) + r'".*?needle:\s*"([^"]+)"', content, re.DOTALL)
            if match:
                db_needle = match.group(1)
            mod_match = re.search(r'name:\s*"' + re.escape(dn) + r'".*?module:\s*"([^"]+)"', content, re.DOTALL)
            if mod_match:
                db_module = mod_match.group(1)
            break
    
    results.append({
        'name': name,
        'in_db': found_in_db,
        'db_needle': db_needle[:80] if db_needle else 'NOT IN DB',
        'db_module': db_module,
        'friend_dll': info['dll'],
    })

print("=== FRIEND'S PATTERNS STATUS ===\n")
print(f"{'Name':<35} {'In DB?':<8} {'Module':<20} {'Needle (first 60 chars)'}")
print("-" * 120)
for r in sorted(results, key=lambda x: (not x['in_db'], x['name'])):
    status = "YES" if r['in_db'] else "NO"
    print(f"{r['name']:<35} {status:<8} {r['db_module']:<20} {r['db_needle'][:60]}")

in_db = sum(1 for r in results if r['in_db'])
not_in_db = sum(1 for r in results if not r['in_db'])
print(f"\nTotal: {len(results)} patterns")
print(f"In database: {in_db}")
print(f"NOT in database: {not_in_db}")
