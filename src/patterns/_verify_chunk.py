import re, json, ida_nalt, ida_segment, ida_bytes, idautils

EXPECTED = "engine2.dll"   # rewritten per chunk via marker
IDX0 = 0                   # marker: slice
IDX1 = 70                  # marker: slice
_cfg = open(r"D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\src\patterns\_chunk_cfg.txt").read().split()
EXPECTED, IDX0, IDX1 = _cfg[0], int(_cfg[1]), int(_cfg[2])

mod = ida_nalt.get_root_filename()
if mod != EXPECTED:
    print("VERIFY_JSON " + json.dumps({"error": "module_mismatch", "module": mod, "expected": EXPECTED}))
else:
    text = open(r"D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\src\patterns\database.rs", encoding="utf-8", errors="replace").read()
    entries = []
    for seg_txt in text.split("Pattern {")[1:]:
        mn = re.search(r'name:\s*"([^"]+)"', seg_txt)
        mm = re.search(r'module:\s*"([^"]+)"', seg_txt)
        mn2 = re.search(r'needle:\s*"([^"]+)"', seg_txt)
        if mn and mm and mn2 and mm.group(1) == EXPECTED:
            entries.append((mn.group(1), mn2.group(1)))
    chunk = entries[IDX0:IDX1]
    # scan segments that can hold code or string needles
    SB = []
    for s in idautils.Segments():
        seg = ida_segment.getseg(s)
        nm = ida_segment.get_segm_name(seg)
        if nm in (".text", ".rdata", ".data"):
            b = ida_bytes.get_bytes(s, seg.size())
            if b:
                SB.append((nm, b))
    globals().update(locals())
    def cnt(pat):
        toks = pat.split()
        rx_parts = []
        for t in toks:
            if t in ("?", "??"):
                rx_parts.append(b"..")
            else:
                try:
                    rx_parts.append(bytes([int(t, 16)]))
                except Exception:
                    return -1
        rx = b"".join(rx_parts)
        total = 0
        for nm, b in SB:
            total += len(re.findall(b"(?=" + rx + b")", b))
            if total > 64:
                break
        return total
    results = []
    for name, needle in chunk:
        results.append({"name": name, "n": cnt(needle)})
    print("VERIFY_JSON " + json.dumps({"module": mod, "total_entries": len(entries), "chunk": [IDX0, IDX1], "results": results}))
