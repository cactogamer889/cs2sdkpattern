import idaapi, idc, ida_bytes, idautils
root = idaapi.get_root_filename()
print(f"INST:{root}")

def fp(ea, n=32):
    f = idaapi.get_func(ea)
    if not f: return "NOFUNC"
    return " ".join(f"{ida_bytes.get_byte(f.start_ea + i):02x}" for i in range(n))

def fb(keywords):
    for s in idautils.Strings():
        t = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
        if not t: continue
        d = t.decode(errors='ignore')
        for kw in keywords:
            if kw in d:
                for x in idautils.XrefsTo(s.ea):
                    fn = idaapi.get_func(x.frm)
                    if fn: return (fn.start_ea, d[:80])
    return None

if root == "scenesystem.dll":
    for n, kw in [("pSceneSystem", ["SceneSystem_002"]), ("DrawAgg", ["CAggregateSceneObject::GatherData"]), ("UpdateLight", ["UpdateAOProxySceneObject"])]:
        r = fb(kw)
        if r: print(f"OK|{n}|{hex(r[0])}|{fp(r[0])}|{r[1]}")
        else: print(f"MISS|{n}")
print(f"END:{root}")
