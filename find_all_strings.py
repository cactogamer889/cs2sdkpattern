import idaapi, idc, ida_bytes, idautils

root = idaapi.get_root_filename()
print(f"=== {root} ===")

def get_pattern(ea, n=32):
    func = idaapi.get_func(ea)
    if not func:
        return None
    base = func.start_ea
    return " ".join(f"{ida_bytes.get_byte(base + i):02x}" for i in range(n))

def find_convar_func(name):
    """Find the function that reads a ConVar by string search (contains match)"""
    target_ea = None
    for s in idautils.Strings():
        txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
        if txt:
            d = txt.decode(errors='ignore')
            if name.lower() in d.lower() and len(d) < len(name) + 5:
                target_ea = s.ea
                print(f"  Found string: 0x{s.ea:x}: '{d}'")
                break
    if not target_ea:
        # Try with just the name as part of longer string
        for s in idautils.Strings():
            txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
            if txt:
                d = txt.decode(errors='ignore')
                if d == name:
                    target_ea = s.ea
                    print(f"  Found exact string: 0x{s.ea:x}: '{d}'")
                    break
    if not target_ea:
        print(f"  String '{name}' NOT FOUND in string table")
        return None

    for x in idautils.XrefsTo(target_ea):
        fn = idaapi.get_func(x.frm)
        if fn:
            print(f"  Code xref: 0x{x.frm:x} in {idaapi.get_func_name(fn.start_ea)}")
            return fn.start_ea
        else:
            struct_addr = x.frm
            print(f"  Data xref: 0x{struct_addr:x}")
            for x2 in idautils.XrefsTo(struct_addr):
                fn2 = idaapi.get_func(x2.frm)
                if fn2:
                    print(f"  -> Code using ConVar: 0x{x2.frm:x} in {idaapi.get_func_name(fn2.start_ea)}")
                    return fn2.start_ea
    return None

# Search for ALL strings containing our keywords
print("\n--- All strings containing target keywords ---")
keywords = ["r_drawskybox", "r_showscene", "DebugDraw", "drawobject", "drawskybox",
            "legacydraw", "sceneobject", "skyboxarray", "drawarray"]
found_strings = []
for s in idautils.Strings():
    txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
    if txt:
        d = txt.decode(errors='ignore')
        for kw in keywords:
            if kw.lower() in d.lower():
                refs = list(idautils.XrefsTo(s.ea))
                found_strings.append((s.ea, d[:100], len(refs)))
                break

print(f"Found {len(found_strings)} matching strings")
for ea, txt, nrefs in found_strings[:30]:
    print(f"  0x{ea:x} ({nrefs} refs): {txt}")

print(f"\n=== DONE ===")
