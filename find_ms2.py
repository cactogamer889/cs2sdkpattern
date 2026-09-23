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
            if kw in d:
                for x in idautils.XrefsTo(s.ea):
                    fn = idaapi.get_func(x.frm)
                    if fn:
                        return (fn.start_ea, d[:120])
    return None

targets = {
    "GetVertexShaderInputSignature": ["VertexShaderInput", "GetVertexShaderInputSignature"],
    "LoadShadersAndSetupModes": ["LoadShaders", "SetupModes"],
    "ApplyMaterialVarsForBatch": ["ApplyMaterialVars", "BatchMat"],
    "FindOrCreateStaticComboData_CacheGate": ["StaticCombo", "CacheGate", "FindOrCreateStatic"],
    "PrepareSceneMaterial": ["PrepareSceneMaterial"],
}

for name, keywords in targets.items():
    r = find_func_by_string(keywords)
    if r:
        addr, s = r
        pat = get_pattern(addr)
        print(f"{name}: 0x{addr:x} (str: {s})")
        print(f"  Pattern: {pat}")
    else:
        print(f"{name}: NOT FOUND in {root}")

# Also search all strings for any remaining keywords
print("\n--- Broad search ---")
for s in idautils.Strings():
    txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
    if not txt:
        continue
    d = txt.decode(errors='ignore')
    for kw in ["VertexShader", "LoadShader", "ApplyMaterial", "StaticCombo", "PrepareScene", "CacheGate", "SceneMaterial", "InputSignature"]:
        if kw in d:
            refs = list(idautils.XrefsTo(s.ea))
            code_refs = [x for x in refs if idaapi.get_func(x.frm)]
            if code_refs:
                fn = idaapi.get_func(code_refs[0].frm)
                pat = get_pattern(fn.start_ea) if fn else "N/A"
                print(f"  [{kw}] 0x{s.ea:x}: {d[:80]} -> func 0x{fn.start_ea:x} pat={pat}")
            elif refs:
                print(f"  [{kw}] 0x{s.ea:x}: {d[:80]} -> DATA xref only")
            break

print(f"=== DONE: {root} ===")
