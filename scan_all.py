import idaapi, idc, ida_bytes, idautils
r = idaapi.get_root_filename()
print(f"INST:{r}")

def fp(ea):
    f = idaapi.get_func(ea)
    if not f: return "nf"
    return " ".join(f"{ida_bytes.get_byte(f.start_ea + i):02x}" for i in range(32))

def fb(kws, exact=False):
    for s in idautils.Strings():
        t = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
        if not t: continue
        d = t.decode(errors='ignore')
        for kw in kws:
            if (d == kw) if exact else (kw in d):
                for x in idautils.XrefsTo(s.ea):
                    fn = idaapi.get_func(x.frm)
                    if fn: return (fn.start_ea, d[:60])
    return None

T = {}
if r == "scenesystem.dll":
    T = {"pSS": ["SceneSystem_002"], "DrawAgg": ["CAggregateSceneObject::GatherData"], "UpdLight": ["UpdateAOProxySceneObject"], "skybox": (["r_drawskybox"], True), "scnobj": (["r_showsceneobjectbounds"], True)}
elif r == "materialsystem2.dll":
    T = {"GetVSI": ["GetVertexShaderInputSignature"], "LoadSh": ["LoadShadersAndSetupModes"], "FindSCD": ["FindOrCreateStaticComboData"], "PrepSM": ["PrepareSceneMaterial"]}

for n, v in T.items():
    if isinstance(v, tuple): kws, ex = v
    else: kws, ex = v, False
    r2 = fb(kws, ex)
    if r2: print(f"OK|{n}|{hex(r2[0])}|{fp(r2[0])}|{r2[1]}")
    else: print(f"MISS|{n}")
print(f"END:{r}")
