import idaapi, idc, ida_bytes, idautils
import json

root = idaapi.get_root_filename()
print(f"=== {root} ===")

def get_pattern(ea, n=32):
    func = idaapi.get_func(ea)
    if not func:
        return None
    base = func.start_ea
    return " ".join(f"{ida_bytes.get_byte(base + i):02x}" for i in range(n))

# List ALL strings containing our target keywords  
keywords = ["Shader", "Material", "Combo", "SceneMaterial", "VertexShader", "LoadShader", "Apply", "Batch", "StaticCombo", "CacheGate", "Prepare"]
found = []
for s in idautils.Strings():
    txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
    if not txt:
        continue
    d = txt.decode(errors='ignore')
    if len(d) < 5 or len(d) > 200:
        continue
    # Only show strings that look like function names (CamelCase, no spaces mostly)
    if any(kw in d for kw in keywords):
        refs = list(idautils.XrefsTo(s.ea))
        code_refs = [x for x in refs if idaapi.get_func(x.frm)]
        if code_refs:
            fn = idaapi.get_func(code_refs[0].frm)
            fn_name = idaapi.get_func_name(fn.start_ea) if fn else "?"
            found.append((s.ea, d[:100], fn_name, hex(fn.start_ea) if fn else "?"))

# Print only unique function references
seen = set()
for ea, txt, fn_name, fn_addr in found:
    key = (txt, fn_addr)
    if key not in seen:
        seen.add(key)
        print(f"  0x{ea:x}: {txt}")
        print(f"    -> {fn_name} @ {fn_addr}")
