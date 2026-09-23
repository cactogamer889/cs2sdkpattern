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
    """Find the function that reads a ConVar"""
    target_ea = None
    for s in idautils.Strings():
        txt = idc.get_strlit_contents(s.ea, -1, idc.STRTYPE_C)
        if txt and txt.decode(errors='ignore') == name:
            target_ea = s.ea
            break
    if not target_ea:
        print(f"  String '{name}' not found")
        return None

    print(f"  String '{name}' at 0x{target_ea:x}")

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

targets = ["r_drawskybox", "r_showsceneobjectbounds", "DebugDrawObjects"]

for name in targets:
    print(f"\n--- {name} ---")
    func = find_convar_func(name)
    if func:
        pat = get_pattern(func)
        print(f"  Function: 0x{func:x}")
        print(f"  Pattern: {pat}")
    else:
        print(f"  NOT FOUND")

print(f"\n=== DONE ===")
