import idaapi, idc, ida_bytes, idautils

root = idaapi.get_root_filename()
print(f"=== {root} ===")

def get_pattern(ea, n=32):
    func = idaapi.get_func(ea)
    if not func:
        return None
    base = func.start_ea
    return " ".join(f"{ida_bytes.get_byte(base + i):02x}" for i in range(n))

def find_func_by_string(keywords):
    for s in idautils.Strings():
        txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
        if not txt:
            continue
        d = txt.decode(errors='ignore')
        for kw in keywords:
            if kw.lower() in d.lower():
                for x in idautils.XrefsTo(s.ea):
                    fn = idaapi.get_func(x.frm)
                    if fn:
                        return (fn.start_ea, d[:120])
    return None

def find_func_by_data_ref_string(keywords):
    """Search for strings that are only referenced from data sections (e.g. ConVars)"""
    for s in idautils.Strings():
        txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
        if not txt:
            continue
        d = txt.decode(errors='ignore')
        for kw in keywords:
            if kw.lower() in d.lower():
                # Check ALL xrefs including data
                for x in idautils.XrefsTo(s.ea):
                    fn = idaapi.get_func(x.frm)
                    if fn:
                        return (fn.start_ea, d[:120])
                    else:
                        # Data xref - try to find what references this data
                        # This is likely a ConVar struct, find the getter function
                        return (None, d[:120])
    return None

# =================== scenesystem.dll ===================
if root == "scenesystem.dll":
    functions = {
        "pSceneSystem": ["SceneSystem_002"],
        "DrawAggregateObject": ["CAggregateSceneObject::GatherData"],
        "UpdateLightObject": ["UpdateAOProxySceneObject"],
    }
    for name, keywords in functions.items():
        r = find_func_by_string(keywords)
        if r:
            addr, str_found = r
            pattern = get_pattern(addr)
            print(f"{name}: 0x{addr:x}")
            print(f"  Pattern: {pattern}")
        else:
            print(f"{name}: NOT FOUND")

    # Now search for named functions
    print("\n--- Named function search ---")
    for i in range(idaapi.get_func_qty()):
        f = idaapi.getn_func(i)
        name = idaapi.get_func_name(f.start_ea)
        if not name:
            continue
        for kw in ["DrawArray", "DrawSkybox", "SkyboxArray", "DrawObject", "UpdateLight", "DrawScene"]:
            if kw.lower() in name.lower():
                pattern = get_pattern(f.start_ea)
                print(f"  {name}: 0x{f.start_ea:x} -> {pattern}")
                break

    # Search for ConVar r_drawskybox - find the ConVar struct
    print("\n--- ConVar search ---")
    for s in idautils.Strings():
        txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
        if not txt:
            continue
        d = txt.decode(errors='ignore')
        if d == "r_drawskybox" or d == "r_showsceneobjectbounds" or d == "DebugDrawObjects":
            print(f"  ConVar string '{d}' at 0x{s.ea:x}")
            for x in idautils.XrefsTo(s.ea):
                func = idaapi.get_func(x.frm)
                if func:
                    print(f"    Code xref: 0x{x.frm:x} in {idaapi.get_func_name(func.start_ea)}")
                else:
                    print(f"    Data xref: 0x{x.frm:x}")
                    # Show surrounding data
                    for offset in range(-16, 48, 8):
                        addr = x.frm + offset
                        val = ida_bytes.get_qword(addr)
                        print(f"      0x{addr:x}: 0x{val:x}")

# =================== materialsystem2.dll ===================
elif root == "materialsystem2.dll":
    functions = {
        "GetVertexShaderInputSignature": ["VertexShaderInput", "InputSignature"],
        "LoadShadersAndSetupModes": ["LoadShaders", "SetupModes"],
        "ApplyMaterialVarsForBatch": ["ApplyMaterialVars", "BatchMat"],
        "FindOrCreateStaticComboData_CacheGate": ["StaticCombo", "CacheGate"],
        "PrepareSceneMaterial": ["PrepareSceneMaterial", "SceneMaterial"],
    }
    for name, keywords in functions.items():
        r = find_func_by_string(keywords)
        if r:
            addr, str_found = r
            pattern = get_pattern(addr)
            print(f"{name}: 0x{addr:x}")
            print(f"  Pattern: {pattern}")
        else:
            print(f"{name}: NOT FOUND")

    # Named function search
    print("\n--- Named function search ---")
    for i in range(idaapi.get_func_qty()):
        f = idaapi.getn_func(i)
        name = idaapi.get_func_name(f.start_ea)
        if not name:
            continue
        for kw in ["VertexShader", "LoadShader", "ApplyMaterial", "StaticCombo", "PrepareScene", "CacheGate"]:
            if kw.lower() in name.lower():
                pattern = get_pattern(f.start_ea)
                print(f"  {name}: 0x{f.start_ea:x} -> {pattern}")
                break

# =================== Other DLLs ===================
elif root in ["particles.dll", "rendersystemdx11.dll", "soundsystem.dll", "filesystem_stdio.dll", "tier0.dll"]:
    # Generic search for any function containing target keywords
    all_keywords = ["ParticleManager", "particle_manager",
                    "ResourceView", "GetResource",
                    "SoundChannels", "sound_channels",
                    "IFileSystem", "CloseFile",
                    "i_cvar", "CCvar"]
    for kw in all_keywords:
        r = find_func_by_string([kw])
        if r:
            addr, str_found = r
            pattern = get_pattern(addr)
            print(f"  {kw}: 0x{addr:x} (str: {str_found}) -> {pattern}")
        else:
            print(f"  {kw}: NOT FOUND")

    # Named function search
    print("\n--- Named function search ---")
    for i in range(idaapi.get_func_qty()):
        f = idaapi.getn_func(i)
        name = idaapi.get_func_name(f.start_ea)
        if not name:
            continue
        for kw in ["GetParticleManager", "GetResourceView", "SoundChannel", "i_cvar", "FileSystem"]:
            if kw.lower() in name.lower():
                pattern = get_pattern(f.start_ea)
                print(f"  {name}: 0x{f.start_ea:x} -> {pattern}")
                break

else:
    print(f"Unknown DLL: {root}")
