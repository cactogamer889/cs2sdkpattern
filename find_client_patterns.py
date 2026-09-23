import idautils
import idc
import idaapi
import struct

def get_30_bytes_at(ea):
    """Get 30 bytes at address as space-separated hex"""
    result = []
    for i in range(30):
        b = idc.get_wide_byte(ea + i)
        result.append(f"{b:02x}")
    return " ".join(result)

def is_rip_relative(ea, size=7):
    """Check if instruction at ea uses RIP-relative addressing"""
    # x64 LEA reg, [rip+disp32] = 48 8d 05/0d/15/1d/25/2d/35/3d
    # x64 MOV reg, [rip+disp32] = 48 8b 05/0d/15/1d/25/2d/35/3d  
    # x64 MOV [rip+disp32], reg = 48 89 05/0d/15/1d/25/2d/35/3d
    b0 = idc.get_wide_byte(ea)
    b1 = idc.get_wide_byte(ea + 1)
    
    if b0 == 0x48 or b0 == 0x4c:
        if b1 == 0x8d or b1 == 0x8b or b1 == 0x89:
            b2 = idc.get_wide_byte(ea + 2)
            if b2 in [0x05, 0x0d, 0x15, 0x1d, 0x25, 0x2d, 0x35, 0x3d]:
                return (b2, 7)  # RIP-relative, 7 bytes total
    
    # 8b 0d/15/1d/25/2d/35/3d (32-bit MOV with RIP)
    if b0 == 0x8b:
        if b1 in [0x0d, 0x15, 0x1d, 0x25, 0x2d, 0x35, 0x3d]:
            return (b1, 6)  # 6 bytes
    
    # 8d 0d/15/1d/25/2d/35/3d (32-bit LEA with RIP)
    if b0 == 0x8d:
        if b1 in [0x0d, 0x15, 0x1d, 0x25, 0x2d, 0x35, 0x3d]:
            return (b1, 6)
    
    # E8 rel32 (CALL) - 5 bytes
    if b0 == 0xe8:
        return (b0, 5)
    
    # 0f 8x rel32 (conditional jump) - 6 bytes
    if b0 == 0x0f and (b1 >= 0x80 and b1 <= 0x8f):
        return (b1, 6)
    
    # E9 rel32 (JMP) - 5 bytes
    if b0 == 0xe9:
        return (b0, 5)
    
    return None

def build_pattern(ea, length=30):
    """Build a byte pattern with ?? for RIP-relative displacements"""
    pattern_bytes = []
    rip_offsets = set()  # Track which byte offsets are RIP-relative displacement bytes
    
    i = 0
    while i < length:
        b = idc.get_wide_byte(ea + i)
        b0 = idc.get_wide_byte(ea + i)
        b1 = idc.get_wide_byte(ea + i + 1)
        
        is_rip = False
        insn_len = 1
        
        # Check for 7-byte RIP-relative (REX + opcode + modrm + disp32)
        if (b0 in [0x48, 0x4c] and b1 in [0x8d, 0x8b, 0x89]):
            b2 = idc.get_wide_byte(ea + i + 2)
            if b2 in [0x05, 0x0d, 0x15, 0x1d, 0x25, 0x2d, 0x35, 0x3d]:
                if i + 7 <= length:
                    # REX + opcode + modrm + 4 displacement bytes
                    pattern_bytes.append(f"{b0:02x}")
                    pattern_bytes.append(f"{b1:02x}")
                    pattern_bytes.append(f"{b2:02x}")
                    pattern_bytes.extend(["??", "??", "??", "??"])
                    i += 7
                    continue
        
        # Check for 6-byte RIP-relative (opcode + modrm + disp32)
        if b0 in [0x8b, 0x8d] and b1 in [0x0d, 0x15, 0x1d, 0x25, 0x2d, 0x35, 0x3d]:
            if i + 6 <= length:
                pattern_bytes.append(f"{b0:02x}")
                pattern_bytes.append(f"{b1:02x}")
                pattern_bytes.extend(["??", "??", "??", "??"])
                i += 6
                continue
        
        # Check for E8 rel32 (CALL)
        if b0 == 0xe8 and i + 5 <= length:
            pattern_bytes.append(f"{b0:02x}")
            pattern_bytes.extend(["??", "??", "??", "??"])
            i += 5
            continue
        
        # Check for E9 rel32 (JMP)
        if b0 == 0xe9 and i + 5 <= length:
            pattern_bytes.append(f"{b0:02x}")
            pattern_bytes.extend(["??", "??", "??", "??"])
            i += 5
            continue
        
        # Check for 0f 8x rel32 (conditional jump)
        if b0 == 0x0f and 0x80 <= b1 <= 0x8f and i + 6 <= length:
            pattern_bytes.append(f"{b0:02x}")
            pattern_bytes.append(f"{b1:02x}")
            pattern_bytes.extend(["??", "??", "??", "??"])
            i += 6
            continue
        
        # Regular byte
        pattern_bytes.append(f"{b0:02x}")
        i += 1
    
    return " ".join(pattern_bytes[:length])

def count_pattern_matches(pattern):
    """Count matches using idc.find_binary"""
    count = 0
    ea = idc.MIN_EA
    while count < 2000:
        found = idc.find_binary(ea, idc.SEARCH_DOWN, pattern.replace("??", "?"))
        if found == idc.BADADDR:
            break
        count += 1
        ea = found + 1
    return count

def find_unique_pattern(ea, max_len=40):
    """Find a unique pattern starting at ea, expanding length as needed"""
    for length in range(20, max_len + 1):
        pattern = build_pattern(ea, length)
        count = count_pattern_matches(pattern)
        if count == 1:
            return pattern, length
    return None, 0

# Main search
target_strings = {
    "AddNametagEntity": ["nametag", "C_NametagModule", "NametagModule", "addnametag"],
    "AutowallInit": ["AutowallInit", "autowall_init", "CAutoWall", "Autowall"],
    "AutowallTraceData": ["AutowallTrace", "autowall_trace"],
    "AutowallTracePos": ["autowall_trace_pos", "AutowallTracePos"],
    "BuildTemplateMaterialFromFile": ["BuildTemplate", "TemplateMaterial", "template_material"],
    "C_CSWeaponBaseGun_GetSpread": ["GetSpread", "get_spread", "C_CSWeaponBaseGun"],
    "C_EconEntity_BuildLegacyWeaponSkinMaterial": ["weapon_skin_force_legacy", "LegacyWeaponSkin", "weapon_skin"],
    "ClipRayToEntity": ["ClipRay", "clipray", "ClipRayToEntity"],
    "DrawSmokeArray": ["DrawSmoke", "SmokeArray", "smoke_volume", "DrawSmokeVolume"],
    "FlashOverlay": ["FlashOverlay", "flash_overlay"],
    "GlobalLightUpdateState": ["GlobalLightUpdate", "global_light_update"],
    "HandleEntityList": ["HandleEntity", "handle_entity", "entity_list"],
    "OnVoteResult": ["VoteResult", "vote_result", "OnVoteResult"],
    "OverrideView": ["OverrideView", "override_view", "C_CsmFovOverride"],
    "RenderDecals": ["CDecalGameSystem", "UpdateDecals", "render_decals"],
    "TraceShape": ["TraceShape", "trace_shape"],
    "WeaponGetEntityIndex": ["GetEntityIndex", "get_entity_index"],
    "WeaponUpdateMesh": ["UpdateMesh", "update_mesh"],
    "WeaponUpdateSkin": ["UpdateSkin", "update_skin", "weapon_skin_update"],
    "GetCommandContext": ["CommandContext", "command_context", "GetCommandContext"],
}

# Search for strings
si = idautils.Strings()
string_map = {}
for s in si:
    s_str = str(s)
    for func_name, search_terms in target_strings.items():
        for term in search_terms:
            if term.lower() in s_str.lower():
                if func_name not in string_map:
                    string_map[func_name] = {}
                if term not in string_map[func_name]:
                    string_map[func_name][term] = []
                if len(string_map[func_name][term]) < 3:
                    string_map[func_name][term].append(s.ea)

# For each target, find xrefs and build patterns
results = {}
for func_name, terms in string_map.items():
    print(f"\n=== {func_name} ===")
    for term, addrs in terms.items():
        print(f"  String '{term}' at: {[hex(a) for a in addrs]}")
    
    # Try each string and its xrefs
    best_pattern = None
    best_ea = None
    
    for term, addrs in terms.items():
        if best_pattern:
            break
        for str_addr in addrs:
            if best_pattern:
                break
            # Find code xrefs
            for xref in idautils.XrefsTo(str_addr):
                if xref.type == idc.XREF_DATA:
                    # This is a data xref, look for the function
                    code_xrefs = list(idautils.CodeRefsTo(str_addr, 0))
                    if code_xrefs:
                        for cx in code_xrefs:
                            func = idc.get_func_attr(cx, idc.FUNCATTR_START)
                            if func != idc.BADADDR:
                                pattern, length = find_unique_pattern(func)
                                if pattern:
                                    best_pattern = pattern
                                    best_ea = func
                                    break
                    # Try the function containing the xref addr
                    func = idc.get_func_attr(xref.frm, idc.FUNCATTR_START)
                    if func != idc.BADADDR:
                        pattern, length = find_unique_pattern(func)
                        if pattern:
                            best_pattern = pattern
                            best_ea = func
                            break
    
    if best_pattern:
        results[func_name] = {"pattern": best_pattern, "ea": hex(best_ea), "status": "ok"}
        print(f"  => Found at {hex(best_ea)}, pattern: {best_pattern[:80]}...")
    else:
        results[func_name] = {"pattern": None, "ea": None, "status": "not_found"}
        print(f"  => NOT FOUND")

print("\n\n=== SUMMARY ===")
for k, v in results.items():
    print(f"{k}: {v['status']} at {v['ea']}")
    if v['pattern']:
        print(f"  Pattern: {v['pattern']}")
