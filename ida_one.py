import idaapi, idc, ida_bytes, idautils, os
root = idaapi.get_root_filename()
out = []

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
                    if fn: return (fn.start_ea, d[:80])
    return None

T = {}
if root == "scenesystem.dll":
    T = {"pSS": ["SceneSystem_002"], "DrawAgg": ["CAggregateSceneObject::GatherData"], "UpdLight": ["UpdateAOProxySceneObject"], "DbgDraw": ["DebugDrawObjects"], "skybox": (["r_drawskybox"], True), "scnobj": (["r_showsceneobjectbounds"], True)}
elif root == "materialsystem2.dll":
    T = {"GetVSI": ["GetVertexShaderInputSignature"], "LoadSh": ["LoadShadersAndSetupModes"], "AppMat": ["ApplyMaterialVarsForBatch"], "FindSCD": ["FindOrCreateStaticComboData"], "PrepSM": ["PrepareSceneMaterial"]}

for n, v in T.items():
    if isinstance(v, tuple): kws, ex = v
    else: kws, ex = v, False
    r = fb(kws, ex)
    if r: out.append(f"OK|{n}|{hex(r[0])}|{fp(r[0])}|{r[1]}")
    else: out.append(f"MISS|{n}")

result = f"INST:{root}\n" + "\n".join(out) + f"\nEND:{root}"
print(result)

# Write next to IDB
try:
    idb = idc.get_idb_path()
    d = os.path.dirname(idb)
    p = os.path.join(d, f"RESULT_{root}.txt")
    with open(p, "w") as f:
        f.write(result)
    print(f"SAVED:{p}")
except Exception as e:
    print(f"ERR:{e}")
