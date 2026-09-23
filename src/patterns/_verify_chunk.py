import re, json, time, ida_nalt, ida_segment, ida_bytes, idautils

BASE = r"D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\src\patterns"
_cfgp = BASE + r"\_chunk_cfg.txt"
_outp = BASE + r"\_verify_out.jsonl"
_cfg = open(_cfgp).read().split()
EXPECTED = _cfg[0]
START = int(_cfg[1])
BUDGET = float(_cfg[2]) if len(_cfg) > 2 else 20.0

mod = ida_nalt.get_root_filename()
if mod != EXPECTED:
    print("MISMATCH got=%s want=%s at=%d" % (mod, EXPECTED, START))
else:
    text = open(BASE + r"\database.rs", encoding="utf-8", errors="replace").read()
    entries = []
    for seg_txt in text.split("Pattern {")[1:]:
        mn = re.search(r'name:\s*"([^"]+)"', seg_txt)
        mm = re.search(r'module:\s*"([^"]+)"', seg_txt)
        mn2 = re.search(r'needle:\s*"([^"]+)"', seg_txt)
        if mn and mm and mn2 and mm.group(1) == EXPECTED:
            entries.append((mn.group(1), mn2.group(1)))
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
        rx_parts = []
        for t in pat.split():
            if t in ("?", "??"):
                rx_parts.append(b"..")
            else:
                try:
                    rx_parts.append(re.escape(bytes([int(t, 16)])))
                except Exception:
                    return -1
        rx = b"".join(rx_parts)
        total = 0
        for nm, bseg in SB:
            total += len(re.findall(b"(?=" + rx + b")", bseg))
            if total > 64:
                break
        return total
    t0 = time.time()
    i = START
    out = open(_outp, "a", encoding="utf-8")
    while i < len(entries):
        name, needle = entries[i]
        out.write(json.dumps({"m": EXPECTED, "i": i, "name": name, "n": cnt(needle)}) + "\n")
        i += 1
        if time.time() - t0 > BUDGET:
            break
    out.close()
    open(_cfgp, "w").write("%s %d %s" % (EXPECTED, i, BUDGET))
    print("PROGRESS module=%s done_until=%d/%d elapsed=%.1fs" % (mod, i, len(entries), time.time() - t0))
