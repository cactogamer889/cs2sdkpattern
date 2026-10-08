#!/usr/bin/env python3
"""gen_functions.py — grab EVERY function from the CS2 game DLLs.

Walks each module's PE exception directory (.pdata / RUNTIME_FUNCTION table),
one entry per function {begin, end, unwind}, and overlays the pattern-DB
names (site/public/data/patterns/patterns.json) so named signatures show as
their real name and everything else keeps the IDA-style `sub_<VA>` label
derived client-side from image_base + rva.

Output: site/public/data/functions.json (the site's Functions tab, lazy
loaded — vtables.json precedent). No live cs2.exe needed: pure disk PE read.
No memflow, no pefile dependency.

Run:  python tools/gen_functions.py
"""

from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "public" / "data"
PATTERNS = DATA / "patterns" / "patterns.json"
OUT = DATA / "functions.json"

# The 16 modules the dump tracks (matches patterns.json `modules` list).
CS2 = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive")
ROOTS = [CS2 / r"game\csgo\bin\win64", CS2 / r"game\bin\win64"]


def rva_to_off(sections, rva):
    for va, vsz, raw, rsz in sections:
        if va <= rva < va + max(vsz, rsz):
            delta = rva - va
            if delta < rsz:
                return raw + delta
    return None


def pdata_functions(path: Path):
    """Yield (rva, size, image_base) for every RUNTIME_FUNCTION in the module."""
    d = path.read_bytes()
    pe = struct.unpack_from("<I", d, 0x3C)[0]
    if d[pe : pe + 4] != b"PE\0\0":
        return None
    nsec = struct.unpack_from("<H", d, pe + 6)[0]
    optsz = struct.unpack_from("<H", d, pe + 20)[0]
    opt = pe + 24
    magic = struct.unpack_from("<H", d, opt)[0]
    if magic != 0x20B:  # PE32+ only (all x64 game DLLs)
        return None
    image_base = struct.unpack_from("<Q", d, opt + 24)[0]
    dd = opt + 112  # PE32+ data directories
    exc_rva, exc_size = struct.unpack_from("<II", d, dd + 3 * 8)
    if exc_rva == 0 or exc_size < 12:
        return None

    sections = []
    so = pe + 24 + optsz  # section table follows the full optional header
    for i in range(nsec):
        s = d[so + i * 40 : so + (i + 1) * 40]
        vsz, va, rsz, raw = struct.unpack_from("<IIII", s, 8)
        sections.append((va, vsz, raw, rsz))

    off = rva_to_off(sections, exc_rva)
    if off is None:
        return None
    n = exc_size // 12
    fns = []
    img_size = struct.unpack_from("<I", d, opt + 56)[0]
    for i in range(n):
        begin, end, _unw = struct.unpack_from("<III", d, off + i * 12)
        if begin >= end or end > img_size:
            continue
        fns.append((begin, end - begin))
    fns.sort()
    return image_base, fns


def main() -> int:
    if not PATTERNS.exists():
        print(f"[gen_functions] missing {PATTERNS}", file=sys.stderr)
        return 1
    pat = json.loads(PATTERNS.read_text(encoding="utf-8"))
    # (module, rva) -> primary pattern name  (aliases share the rva; primary wins)
    named: dict[tuple[str, int], str] = {}
    for h in pat.get("patterns", []):
        rva = h.get("rva")
        if rva is None:
            continue
        named.setdefault((h["module"], int(rva)), h["name"])

    modules: dict[str, dict] = {}
    total = 0
    missing = []
    for mod in pat.get("modules", []):
        path = next((r / mod for r in ROOTS if (r / mod).exists()), None)
        if path is None:
            missing.append(mod)
            continue
        res = pdata_functions(path)
        if res is None:
            missing.append(mod)
            continue
        base, fns = res
        rows = []
        for rva, size in fns:
            row = {"r": rva, "s": size}
            nm = named.get((mod, rva))
            if nm:
                row["n"] = nm
            rows.append(row)
        named_n = sum(1 for r in rows if "n" in r)
        modules[mod] = {
            "base": base,
            "count": len(rows),
            "named": named_n,
            "functions": rows,
        }
        total += len(rows)
        print(f"[gen_functions] {mod}: {len(rows)} functions ({named_n} named)")

    out = {
        "build_number": pat.get("build_number"),
        "total": total,
        "named_total": sum(m["named"] for m in modules.values()),
        "modules": modules,
    }
    if missing:
        out["missing_modules"] = missing
    OUT.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    mb = OUT.stat().st_size / 1048576
    print(f"[gen_functions] wrote {OUT} ({mb:.1f} MB, total={total}, named={out['named_total']})")
    if missing:
        print(f"[gen_functions] missing on disk: {missing}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
