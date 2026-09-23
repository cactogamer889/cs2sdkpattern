import idaapi, idc, ida_bytes, idautils

root = idaapi.get_root_filename()
print(f"=== INSTANCE: {root} ===")

def get_pattern(ea, n=32):
    func = idaapi.get_func(ea)
    if not func:
        return None
    base = func.start_ea
    return " ".join(f"{ida_bytes.get_byte(base + i):02x}" for i in range(n))

def find_func_by_string(keywords, exact=False):
    for s in idautils.Strings():
        txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
        if not txt:
            continue
        d = txt.decode(errors='ignore')
        for kw in keywords:
            if exact:
                if d == kw:
                    for x in idautils.XrefsTo(s.ea):
                        fn = idaapi.get_func(x.frm)
                        if fn:
                            return (fn.start_ea, d[:120])
            else:
                if kw in d:
                    for x in idautils.XrefsTo(s.ea):
                        fn = idaapi.get_func(x.frm)
                        if fn:
                            return (fn.start_ea, d[:120])
    return None

results = {}

# scenesystem.dll
if root == "scenesystem.dll":
    targets = {
        "pSceneSystem": (["SceneSystem_002"], False),
        "DrawAggregateObject": (["CAggregateSceneObject::GatherData"], False),
        "UpdateLightObject": (["UpdateAOProxySceneObject"], False),
        "DrawObject_legacy": (["DebugDrawObjects"], False),
        "draw_skybox_array": (["r_drawskybox"], True),
        "draw_scene_object_array": (["r_showsceneobjectbounds"], True),
    }
    for name, (kws, exact) in targets.items():
        r = find_func_by_string(kws, exact)
        if r:
            results[name] = {"addr": hex(r[0]), "pattern": get_pattern(r[0]), "str": r[1]}
        else:
            results[name] = {"addr": None, "pattern": None, "str": "NOT FOUND"}

# materialsystem2.dll
elif root == "materialsystem2.dll":
    targets = {
        "GetVertexShaderInputSignature": (["GetVertexShaderInputSignature"], False),
        "LoadShadersAndSetupModes": (["LoadShadersAndSetupModes"], False),
        "ApplyMaterialVarsForBatch": (["ApplyMaterialVarsForBatch"], False),
        "FindOrCreateStaticComboData_CacheGate": (["FindOrCreateStaticComboData"], False),
        "PrepareSceneMaterial": (["PrepareSceneMaterial"], False),
    }
    for name, (kws, exact) in targets.items():
        r = find_func_by_string(kws, exact)
        if r:
            results[name] = {"addr": hex(r[0]), "pattern": get_pattern(r[0]), "str": r[1]}
        else:
            results[name] = {"addr": None, "pattern": None, "str": "NOT FOUND"}

# particles.dll
elif root == "particles.dll":
    r = find_func_by_string(["ParticleManager", "particle_manager"])
    if r:
        results["GetParticleManager"] = {"addr": hex(r[0]), "pattern": get_pattern(r[0]), "str": r[1]}

# rendersystemdx11.dll
elif root == "rendersystemdx11.dll":
    r = find_func_by_string(["ResourceView", "GetResourceView"])
    if r:
        results["GetResourceView"] = {"addr": hex(r[0]), "pattern": get_pattern(r[0]), "str": r[1]}

# soundsystem.dll
elif root == "soundsystem.dll":
    r = find_func_by_string(["SoundChannels", "sound_channels"])
    if r:
        results["pSoundChannels"] = {"addr": hex(r[0]), "pattern": get_pattern(r[0]), "str": r[1]}

# filesystem_stdio.dll
elif root == "filesystem_stdio.dll":
    r = find_func_by_string(["IFileSystem", "CloseFile"])
    if r:
        results["filesystem_close"] = {"addr": hex(r[0]), "pattern": get_pattern(r[0]), "str": r[1]}

# tier0.dll
elif root == "tier0.dll":
    r = find_func_by_string(["i_cvar", "CCvar"])
    if r:
        results["i_cvar"] = {"addr": hex(r[0]), "pattern": get_pattern(r[0]), "str": r[1]}

for name, data in results.items():
    print(f"RESULT|{name}|{data['addr']}|{data['pattern']}|{data['str']}")

print(f"=== END: {root} ===")
