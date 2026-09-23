import idaapi, idc, ida_bytes, idautils
import json

root = idaapi.get_root_filename()
print(f"=== Instance: {root} ===")

def get_pattern(ea, n=32):
    func = idaapi.get_func(ea)
    if not func:
        return "NO_FUNC"
    base = func.start_ea
    return " ".join(f"{ida_bytes.get_byte(base + i):02x}" for i in range(n))

def find_func_by_string(keywords):
    """Find first function that references a string matching keywords"""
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
                        return (fn.start_ea, d[:100])
    return None

# Search for all functions
functions = {
    "pSceneSystem": ["SceneSystem_002"],
    "draw_skybox_array": ["r_drawskybox"],
    "DrawObject_legacy": ["DebugDrawObjects"],
    "DrawAggregateObject": ["CAggregateSceneObject::GatherData"],
    "UpdateLightObject": ["UpdateAOProxySceneObject"],
    "draw_scene_object_array": ["r_showsceneobjectbounds"],
}

results = []
for name, keywords in functions.items():
    r = find_func_by_string(keywords)
    if r:
        addr, str_found = r
        pattern = get_pattern(addr)
        results.append({"name": name, "addr": hex(addr), "pattern": pattern, "str": str_found})
        print(f"{name}: 0x{addr:x} (str: {str_found})")
        print(f"  Pattern: {pattern}")
    else:
        results.append({"name": name, "addr": None, "pattern": None, "str": "NOT FOUND"})
        print(f"{name}: NOT FOUND")

print(f"\n=== {root} complete: {len(results)} functions ===")
