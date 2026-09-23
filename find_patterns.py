import ida_bytes, ida_segment, idautils, idc, ida_name, ida_search
import json

file_name = idc.get_input_file_path()
print(f"Running on: {file_name}")

# Get text segment bounds
seg = ida_segment.get_segm_by_name(".text")
if seg:
    print(f".text: {hex(seg.start_ea)} - {hex(seg.end_ea)}")

def read_bytes(ea, size):
    buf = bytearray()
    for i in range(size):
        b = ida_bytes.get_wide_byte(ea + i)
        if b is None:
            return None
        buf.append(b)
    return list(buf)

def bytes_to_pattern(byte_list):
    return " ".join(f"{b:02X}" for b in byte_list)

def get_func_bytes(ea, size=32):
    raw = read_bytes(ea, size)
    if raw and any(b != 0 for b in raw[:4]):
        return bytes_to_pattern(raw)
    return None

# ============================================================
# Phase 1: Find all target functions by string xrefs
# ============================================================

targets_info = {}

# Build a map of all strings -> xrefs
print("\n--- Building string xref map ---")
string_xref_map = {}
for s in idautils.Strings():
    try:
        st = str(s)
        s_ea = s.ea
        xrefs = []
        for xref in idautils.XrefsTo(s_ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                xrefs.append({"from": xref.frm, "func_ea": fn_ea})
        string_xref_map[st] = {"ea": s_ea, "xrefs": xrefs}
    except:
        continue

print(f"Total strings indexed: {len(string_xref_map)}")

# ============================================================
# Phase 2: Find each target function
# ============================================================

# Helper to find a function from string xref
def find_func_from_string(search_str, partial=True):
    results = []
    for st, info in string_xref_map.items():
        if partial and search_str in st:
            for xref in info["xrefs"]:
                results.append(xref["func_ea"])
        elif not partial and st == search_str:
            for xref in info["xrefs"]:
                results.append(xref["func_ea"])
    return list(set(results))

# 1. GetClientSystem - search for CreateInterface pattern or "GetClient"
print("\n--- GetClientSystem ---")
get_client_funcs = find_func_from_string("GetClientSystem")
if get_client_funcs:
    for f in get_client_funcs[:3]:
        pat = get_func_bytes(f)
        if pat:
            targets_info["GetClientSystem"] = {"ea": hex(f), "pattern": pat}
            print(f"  Found: {hex(f)} -> {pat[:80]}")

# 2. pPlantedC4s - data pointer, not function
print("\n--- pPlantedC4s ---")
# Search for PlantedC4 in strings
for st, info in string_xref_map.items():
    if "planted" in st.lower() or "plantedc4" in st.lower():
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")

# 3. pSensitivity - data pointer
print("\n--- pSensitivity ---")
for st, info in string_xref_map.items():
    if "sensitivity" in st.lower():
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")

# 4. ProcessInput
print("\n--- ProcessInput ---")
pi_funcs = find_func_from_string("CClientInput::ProcessInput")
if pi_funcs:
    for f in pi_funcs[:3]:
        pat = get_func_bytes(f)
        if pat:
            targets_info["ProcessInput"] = {"ea": hex(f), "pattern": pat}
            print(f"  Found: {hex(f)} -> {pat[:80]}")

# 5. WeaponGetEntityIndex - "GetEntityIndex"
print("\n--- WeaponGetEntityIndex ---")
gei_funcs = find_func_from_string("GetEntityIndex")
if gei_funcs:
    for f in gei_funcs[:3]:
        pat = get_func_bytes(f)
        if pat:
            targets_info["WeaponGetEntityIndex"] = {"ea": hex(f), "pattern": pat}
            print(f"  Found: {hex(f)} -> {pat[:80]}")

# 6. WeaponUpdateMesh - search "mesh" in string names
print("\n--- WeaponUpdateMesh ---")
for st, info in string_xref_map.items():
    if "mesh" in st.lower() and ("update" in st.lower() or "weapon" in st.lower()):
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")
        for xref in info["xrefs"]:
            pat = get_func_bytes(xref["func_ea"])
            if pat:
                print(f"    Func: {hex(xref['func_ea'])} -> {pat[:80]}")

# 7. WeaponUpdateSkin - search "skin" in string names
print("\n--- WeaponUpdateSkin ---")
for st, info in string_xref_map.items():
    if "skin" in st.lower() and ("update" in st.lower() or "weapon" in st.lower()):
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")
        for xref in info["xrefs"]:
            pat = get_func_bytes(xref["func_ea"])
            if pat:
                print(f"    Func: {hex(xref['func_ea'])} -> {pat[:80]}")

# 8. ValidateDirectChallengeCode
print("\n--- ValidateDirectChallengeCode ---")
vdcc_funcs = find_func_from_string("ValidateDirectChallengeCode")
if vdcc_funcs:
    for f in vdcc_funcs[:3]:
        pat = get_func_bytes(f)
        if pat:
            targets_info["ValidateDirectChallengeCode"] = {"ea": hex(f), "pattern": pat}
            print(f"  Found: {hex(f)} -> {pat[:80]}")

# 9. ShouldShowHudElements
print("\n--- ShouldShowHudElements ---")
she_funcs = find_func_from_string("ShouldShowHudElements")
if she_funcs:
    for f in she_funcs[:3]:
        pat = get_func_bytes(f)
        if pat:
            targets_info["ShouldShowHudElements"] = {"ea": hex(f), "pattern": pat}
            print(f"  Found: {hex(f)} -> {pat[:80]}")

# 10. SetBodyGroup_inv - search InputSetBodyGroup and SetBodyGroup
print("\n--- SetBodyGroup_inv ---")
sbg_funcs = find_func_from_string("InputSetBodyGroup")
if sbg_funcs:
    for f in sbg_funcs[:3]:
        pat = get_func_bytes(f)
        if pat:
            targets_info["SetBodyGroup_inv"] = {"ea": hex(f), "pattern": pat}
            print(f"  Found: {hex(f)} -> {pat[:80]}")

# 11. Spawner_PerTickOrchestrator - search "Spawner" or "Orchestrator"
print("\n--- Spawner_PerTickOrchestrator ---")
for st, info in string_xref_map.items():
    if "orchestrator" in st.lower() or "pertick" in st.lower():
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")

# 12. SpectatorInput
print("\n--- SpectatorInput ---")
for st, info in string_xref_map.items():
    if "spectator" in st.lower() and ("input" in st.lower()):
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")
        for xref in info["xrefs"]:
            pat = get_func_bytes(xref["func_ea"])
            if pat:
                print(f"    Func: {hex(xref['func_ea'])} -> {pat[:80]}")

# 13. TraceBullet / TraceRay
print("\n--- TraceBullet ---")
for st, info in string_xref_map.items():
    if "trace" in st.lower() and ("ray" in st.lower() or "bullet" in st.lower()):
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")

# 14. set_voice_data
print("\n--- set_voice_data ---")
for st, info in string_xref_map.items():
    if "voicedata" in st.lower() or "voice_data" in st.lower():
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")
        for xref in info["xrefs"]:
            pat = get_func_bytes(xref["func_ea"])
            if pat:
                print(f"    Func: {hex(xref['func_ea'])} -> {pat[:80]}")

# 15. set_shader_param
print("\n--- set_shader_param ---")
for st, info in string_xref_map.items():
    if "shader" in st.lower() and ("param" in st.lower() or "set" in st.lower()):
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")

# 16. simulation_player
print("\n--- simulation_player ---")
for st, info in string_xref_map.items():
    if "simulationplayer" in st.lower() or "simulation_player" in st.lower():
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")

# 17. hooks_48895C24 / cgametracemanager_48895424 / inventory_85D20F88
print("\n--- hooks/cgametracemanager/inventory (pattern names) ---")
for st, info in string_xref_map.items():
    if "gametrace" in st.lower() or "tracemanager" in st.lower():
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")

# 18. CCSInventoryManager - find its function
print("\n--- CCSInventoryManager ---")
for st, info in string_xref_map.items():
    if "CCSInventoryManager" == st:
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")
        for xref in info["xrefs"]:
            pat = get_func_bytes(xref["func_ea"])
            if pat:
                print(f"    Func: {hex(xref['func_ea'])} -> {pat[:80]}")

# 19. CCSGameRules
print("\n--- CCSGameRules ---")
for st, info in string_xref_map.items():
    if "CCSGameRules" == st or "g_pGameRules" in st:
        print(f"  String: {st[:60]} at {hex(info['ea'])} xrefs: {len(info['xrefs'])}")
        for xref in info["xrefs"][:3]:
            pat = get_func_bytes(xref["func_ea"])
            if pat:
                print(f"    Func: {hex(xref['func_ea'])} -> {pat[:80]}")

print("\n=== SUMMARY ===")
for name, info in targets_info.items():
    print(f"{name}: {info}")
