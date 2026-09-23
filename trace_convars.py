import idaapi, idc, ida_bytes, idautils

root = idaapi.get_root_filename()
print(f"=== {root} ===")

def get_pattern(ea, n=32):
    func = idaapi.get_func(ea)
    if not func:
        return None
    base = func.start_ea
    return " ".join(f"{ida_bytes.get_byte(base + i):02x}" for i in range(n))

def trace_convar_to_func(name):
    """Trace a ConVar string to the function that reads it"""
    target_ea = None
    for s in idautils.Strings():
        txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
        if txt:
            d = txt.decode(errors='ignore')
            if d == name or (name.lower() in d.lower() and len(d) < len(name) + 3):
                target_ea = s.ea
                break
    if not target_ea:
        print(f"  String '{name}' not found")
        return None

    print(f"  String at 0x{target_ea:x}")

    # Find all xrefs
    all_refs = list(idautils.XrefsTo(target_ea))
    for x in all_refs:
        fn = idaapi.get_func(x.frm)
        if fn:
            print(f"  Direct code xref: 0x{x.frm:x} in {idaapi.get_func_name(fn.start_ea)}")
            return fn.start_ea

        # Data ref - follow to find code
        data_addr = x.frm
        print(f"  Data xref: 0x{data_addr:x}")
        # Show nearby data
        for offset in range(0, 64, 8):
            addr = data_addr + offset
            val = ida_bytes.get_qword(addr)
            name_at = idc.get_name(addr) or ""
            print(f"    +{offset}: 0x{val:x} {name_at}")

        # Find code refs to this data structure
        code_refs = []
        for x2 in idautils.XrefsTo(data_addr):
            fn2 = idaapi.get_func(x2.frm)
            if fn2:
                code_refs.append((x2.frm, fn2.start_ea, idaapi.get_func_name(fn2.start_ea)))

        if code_refs:
            for ref_ea, func_start, func_name in code_refs:
                print(f"  -> Code: 0x{ref_ea:x} in {func_name} (start=0x{func_start:x})")
            # Return the first code ref's function
            return code_refs[0][1]
        else:
            print(f"  -> No code refs to data 0x{data_addr:x}")
            # Try indirect: search for code referencing nearby addresses
            for x2 in idautils.XrefsTo(data_addr):
                fn2 = idaapi.get_func(x2.frm)
                if fn2:
                    return fn2.start_ea

    return None

targets = ["r_drawskybox", "r_showsceneobjectbounds", "DebugDrawObjects"]
results = {}
for name in targets:
    print(f"\n--- {name} ---")
    func = trace_convar_to_func(name)
    if func:
        pat = get_pattern(func)
        print(f"  RESULT: 0x{func:x} -> {pat}")
        results[name] = (func, pat)
    else:
        print(f"  NOT FOUND")

print(f"\n=== DONE ===")
