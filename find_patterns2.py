import ida_bytes, ida_segment, idautils, idc, ida_ua
import json

file_name = idc.get_input_file_path()
print(f"Binary: {file_name}")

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

def verify_pattern_unique(pattern_str):
    """Verify by manual scan."""
    return -1  # Will verify via MCP tools later

results = {}

# ============================================================
# Pattern 1: ProcessInput
# ============================================================
pat = "85 D2 0F 85 ?? ?? ?? ?? 48 8B C4 55 53 41 57 48 8D 68 A1"
n = verify_pattern_unique(pat)
results["ProcessInput"] = {"new_needle": pat, "matches": n, "status": "ok" if n == 1 else "failed"}
print(f"ProcessInput: n={n}")

# ============================================================
# Pattern 2: ShouldShowHudElements
# ============================================================
pat = "48 89 5C 24 08 55 48 8B EC 48 83 EC 40 48 8D 05 ?? ?? ?? ?? 33 DB"
n = verify_pattern_unique(pat)
results["ShouldShowHudElements"] = {"new_needle": pat, "matches": n, "status": "ok" if n == 1 else "failed"}
print(f"ShouldShowHudElements: n={n}")

# ============================================================
# Pattern 3: SetBodyGroup_inv
# ============================================================
pat = "48 89 6C 24 20 57 48 83 EC 60 0F B6 42 18 48 8B FA 48 8B E9 3C 1E 74"
n = verify_pattern_unique(pat)
results["SetBodyGroup_inv"] = {"new_needle": pat, "matches": n, "status": "ok" if n == 1 else "failed"}
print(f"SetBodyGroup_inv: n={n}")

# ============================================================
# Pattern 4: ValidateDirectChallengeCode
# ============================================================
pat = "48 83 EC 28 4C 8D 05 ?? ?? ?? ?? 48 8D 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? E8"
n = verify_pattern_unique(pat)
results["ValidateDirectChallengeCode"] = {"new_needle": pat, "matches": n, "status": "ok" if n == 1 else "failed"}
print(f"ValidateDirectChallengeCode: n={n}")

# ============================================================
# Pattern 5: WeaponGetEntityIndex
# ============================================================
# From xref: function at 0x180321F70
# 40 53 48 83 EC 20 48 8B DA 48 8D 15 ?? ?? ?? ?? 48 8B CB E8 ?? ?? ?? ?? 48 8B C3 48 83 C4 20 5B C3
pat = "40 53 48 83 EC 20 48 8B DA 48 8D 15 ?? ?? ?? ?? 48 8B CB E8"
n = verify_pattern_unique(pat)
results["WeaponGetEntityIndex"] = {"new_needle": pat, "matches": n, "status": "ok" if n == 1 else "failed"}
print(f"WeaponGetEntityIndex: n={n}")

# ============================================================
# Now search for remaining targets
# ============================================================

# Search for GetClientSystem
print("\n--- GetClientSystem ---")
for s in idautils.Strings():
    st = str(s)
    if "VClientSystem" in st or "GetClientSystem" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"  '{st[:50]}' xref {hex(xref.frm)} func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# Search for WeaponUpdateSkin - from known patterns
print("\n--- WeaponUpdateSkin ---")
# Look for C_EconEntity_BuildModernWeaponSkinMaterial and related
for s in idautils.Strings():
    st = str(s)
    if "BuildModernWeaponSkin" in st or "RegenerateWeaponSkin" in st or "UpdateSkin" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"  '{st[:50]}' xref {hex(xref.frm)} func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# Search for WeaponUpdateMesh
print("\n--- WeaponUpdateMesh ---")
for s in idautils.Strings():
    st = str(s)
    if "UpdateMesh" in st or "weapon_mesh" in st or "CSkeletonInstance::UpdateMesh" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"  '{st[:50]}' xref {hex(xref.frm)} func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# Search for SpectatorInput
print("\n--- SpectatorInput ---")
for s in idautils.Strings():
    st = str(s)
    if "SpectatorInput" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"  '{st[:50]}' xref {hex(xref.frm)} func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# Search for Spawner_PerTickOrchestrator
print("\n--- Spawner_PerTickOrchestrator ---")
for s in idautils.Strings():
    st = str(s)
    if "CEntitySpawner" in st and "C_CSWeaponBase" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"  '{st[:60]}' func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# pPlantedC4s - it's a data pointer. Look for "planted_c4" string xrefs
print("\n--- pPlantedC4s ---")
for s in idautils.Strings():
    st = str(s)
    if st == "planted_c4":
        print(f"  String 'planted_c4' at {hex(s.ea)}")
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"    xref {hex(xref.frm)} func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# pSensitivity
print("\n--- pSensitivity ---")
for s in idautils.Strings():
    st = str(s)
    if st == "sensitivity":
        print(f"  String 'sensitivity' at {hex(s.ea)}")
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"    xref {hex(xref.frm)} func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# cgametracemanager - search for game trace related
print("\n--- cgametracemanager ---")
for s in idautils.Strings():
    st = str(s)
    if "CGameTrace" in st and "AV" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    pat = bytes_to_pattern(raw)[:80]
                    print(f"  '{st[:50]}' func {hex(fn_ea)}: {pat}")

# hooks_48895C24 - search for hook-related functions
print("\n--- hooks_48895C24 ---")
# This is a generic pattern name. The "48 89 5C 24" = mov [rsp+xxx], rbx
# Search for functions with this prolog that reference hook strings
for s in idautils.Strings():
    st = str(s)
    if "Hook" in st and "Hookup" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"  '{st[:50]}' func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# inventory_85D20F88
print("\n--- inventory_85D20F88 ---")
# 85 D2 0F 88 = test edx, edx; js ...
# Search for CCSInventoryManager functions
for s in idautils.Strings():
    st = str(s)
    if "CCSInventoryManager" in st and "AV" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"  '{st[:50]}' func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# set_shader_param
print("\n--- set_shader_param ---")
for s in idautils.Strings():
    st = str(s)
    if "SetShaderParameter" in st or "SetFloatValue" in st or "CShaderParam" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"  '{st[:50]}' func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# set_voice_data
print("\n--- set_voice_data ---")
for s in idautils.Strings():
    st = str(s)
    if "ProcessVoiceData" in st or "ProcessServerVoiceData" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"  '{st[:50]}' func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# simulation_player
print("\n--- simulation_player ---")
for s in idautils.Strings():
    st = str(s)
    if "SimulationPlayer" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"  '{st[:50]}' func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

# trace_ray
print("\n--- trace_ray ---")
for s in idautils.Strings():
    st = str(s)
    if "TraceRay" in st or "TraceRayInSpace" in st or "TraceShape" in st:
        for xref in idautils.XrefsTo(s.ea):
            fn_ea = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
            if fn_ea and fn_ea != idc.BADADDR:
                raw = read_bytes(fn_ea, 32)
                if raw and any(b != 0 for b in raw[:4]):
                    print(f"  '{st[:50]}' func {hex(fn_ea)}: {bytes_to_pattern(raw)[:80]}")

print("\n=== RESULTS ===")
print(json.dumps(results, indent=2))
