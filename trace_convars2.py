import idaapi, idc, ida_bytes, idautils

root = idaapi.get_root_filename()
print(f"=== {root} ===")

def get_pattern(ea, n=32):
    func = idaapi.get_func(ea)
    if not func:
        return None
    base = func.start_ea
    return " ".join(f"{ida_bytes.get_byte(base + i):02x}" for i in range(n))

# Hardcoded string addresses from earlier confirmed searches
string_addrs = {
    "r_drawskybox": 0x18058ea40,
    "r_showsceneobjectbounds": 0x18058e5c8,
    "DebugDrawObjects": 0x18058e510,
}

for name, str_addr in string_addrs.items():
    print(f"\n--- {name} at 0x{str_addr:x} ---")
    all_refs = list(idautils.XrefsTo(str_addr))
    print(f"  Total xrefs: {len(all_refs)}")
    for x in all_refs:
        fn = idaapi.get_func(x.frm)
        if fn:
            print(f"  Code xref: 0x{x.frm:x} in {idaapi.get_func_name(fn.start_ea)}")
        else:
            data_addr = x.frm
            print(f"  Data xref: 0x{data_addr:x}")
            # Show nearby data (8 qwords)
            for offset in range(0, 64, 8):
                addr = data_addr + offset
                val = ida_bytes.get_qword(addr)
                print(f"    +{offset}: 0x{val:x}")

            # Find what references this data struct
            for x2 in idautils.XrefsTo(data_addr):
                fn2 = idaapi.get_func(x2.frm)
                if fn2:
                    pat = get_pattern(fn2.start_ea)
                    print(f"  -> Code uses struct: 0x{x2.frm:x} in {idaapi.get_func_name(fn2.start_ea)} (start=0x{fn2.start_ea:x})")
                    print(f"     Pattern: {pat}")

print(f"\n=== DONE ===")
