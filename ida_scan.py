import idaapi, idc, ida_bytes, idautils
OUT = r"D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets"
root = idaapi.get_root_filename()
lines = [f"INST:{root}"]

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

targets = {}
if root == "scenesystem.dll":
    targets = {"pSS": ["SceneSystem_002"], "DrawAgg": ["CAggregateSceneObject::GatherData"], "UpdLight": ["UpdateAOProxySceneObject"], "DbgDraw": ["DebugDrawObjects"], "skybox": (["r_drawskybox"], True), "scnobj": (["r_showsceneobjectbounds"], True)}
elif root == "materialsystem2.dll":
    targets = {"GetVSI": ["GetVertexShaderInputSignature"], "LoadSh": ["LoadShadersAndSetupModes"], "AppMat": ["ApplyMaterialVarsForBatch"], "FindSCD": ["FindOrCreateStaticComboData"], "PrepSM": ["PrepareSceneMaterial"]}
elif root == "particles.dll":
    targets = {"GetPM": ["ParticleManager"]}
elif root == "rendersystemdx11.dll":
    targets = {"GetRV": ["ResourceView"]}
elif root == "soundsystem.dll":
    targets = {"pSC": ["SoundChannels"]}
elif root == "filesystem_stdio.dll":
    targets = {"fsClose": ["CloseFile"]}
elif root == "tier0.dll":
    targets = {"i_cvar": ["i_cvar"]}

for n, v in targets.items():
    if isinstance(v, tuple): kws, ex = v
    else: kws, ex = v, False
    r = fb(kws, ex)
    if r: lines.append(f"OK|{n}|{hex(r[0])}|{fp(r[0])}|{r[1]}")
    else: lines.append(f"MISS|{n}")
lines.append(f"END:{root}")

out = "\n".join(lines)
with open(f"{OUT}\\out_{root}.txt", "w") as f:
    f.write(out)
print(out)
