import idaapi, idc, ida_bytes, idautils

root = idaapi.get_root_filename()
print(f"=== {root} ===")

def get_pattern(ea, n=32):
    func = idaapi.get_func(ea)
    if not func:
        return None
    base = func.start_ea
    return " ".join(f"{ida_bytes.get_byte(base + i):02x}" for i in range(n))

# Search for ALL strings in the binary and print count
str_count = 0
key_strings = {}
for s in idautils.Strings():
    txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
    if not txt:
        continue
    str_count += 1
    d = txt.decode(errors='ignore')
    # Check for our target keywords
    keywords = ["DrawObject", "DrawSkybox", "SkyboxArray", "DrawArray",
                "sceneobject", "r_drawskybox", "r_showscene",
                "DebugDrawObjects", "LegacyDraw",
                "DrawScene", "SceneObject.*Array"]
    for kw in keywords:
        if kw.lower() in d.lower():
            refs = list(idautils.XrefsTo(s.ea))
            code_refs = [x for x in refs if idaapi.get_func(x.frm)]
            data_refs = [x for x in refs if not idaapi.get_func(x.frm)]
            key_strings[d[:80]] = {
                "addr": hex(s.ea),
                "code_xrefs": len(code_refs),
                "data_xrefs": len(data_refs),
                "code_fn": idaapi.get_func_name(code_refs[0].frm) if code_refs else None
            }
            break

print(f"Total strings: {str_count}")
print(f"\nKey strings found: {len(key_strings)}")
for txt, info in sorted(key_strings.items()):
    print(f"  {info['addr']}: {txt}")
    print(f"    code_xrefs={info['code_xrefs']} data_xrefs={info['data_xrefs']} fn={info['code_fn']}")
