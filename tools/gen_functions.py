#!/usr/bin/env python3
"""gen_functions.py — grab EVERY function from the CS2 game DLLs.

Walks each module's PE exception directory (.pdata / RUNTIME_FUNCTION table),
one entry per function {begin, end, unwind}, and overlays every reliable name
source we have so functions show their real name instead of a bare sub_<VA>:

  1. pattern DB names      (site/public/data/patterns/patterns.json)  [curated]
  2. PE exports            (demangled via dbghelp, real symbol names) [real]
  3. vtable method names   (interfaces/vtables.json — recovered names  [real]
                            + demangled RTTI class::vfunc_<index>)
  4. unique string xrefs   (lea rip-rel -> .rdata identifier, one func) [weak]

Priority is highest-first; a function keeps the best name it got. Ambiguous
evidence (a string referenced by >1 function, a shared vtable slot) is dropped.
Output: site/public/data/functions.json (the Functions tab, lazy loaded).

Run:  python tools/gen_functions.py
"""

from __future__ import annotations

import bisect
import ctypes
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "public" / "data"
PATTERNS = DATA / "patterns" / "patterns.json"
VTABLES = DATA / "interfaces" / "vtables.json"
OUT = DATA / "functions.json"

CS2 = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive")
ROOTS = [
    CS2 / r"game\csgo\bin\win64",
    CS2 / r"game\bin\win64",
    Path(r"C:\Program Files (x86)\Steam"),
]

IDENT = re.compile(rb"^[A-Za-z_][A-Za-z0-9_:]{5,79}$")
CLEAN_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{2,60}$")


def rva_to_off(sections, rva):
    for va, vsz, raw, rsz in sections:
        if va <= rva < va + max(vsz, rsz):
            delta = rva - va
            if delta < rsz:
                return raw + delta
    return None


def pe_sections(d):
    pe = struct.unpack_from("<I", d, 0x3C)[0]
    nsec = struct.unpack_from("<H", d, pe + 6)[0]
    optsz = struct.unpack_from("<H", d, pe + 20)[0]
    secs = []
    for i in range(nsec):
        s = d[pe + 24 + optsz + i * 40 : pe + 24 + optsz + (i + 1) * 40]
        nm = s[:8].rstrip(b"\0").decode("ascii", "replace")
        vsz, va, rsz, raw = struct.unpack_from("<IIII", s, 8)
        secs.append((nm, va, vsz, raw, rsz))
    return secs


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
    return image_base, fns, sections, d


_und = None
def demangle(sym: str) -> str:
    """MSVC undecorate -> readable name; falls back to the raw symbol."""
    global _und
    if not sym:
        return sym
    if not sym.startswith(("?", "@", "_")):
        return sym
    try:
        if _und is None:
            _und = ctypes.windll.dbghelp.UnDecorateSymbolName
            _und.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint, ctypes.c_uint]
            _und.restype = ctypes.c_uint
        buf = ctypes.create_string_buffer(4096)
        n = _und(sym.encode("ascii", "replace"), buf, 4096, 0x1000)  # NAME_ONLY
        if n:
            return buf.value.decode("utf-8", "replace")
    except Exception:
        pass
    return sym


def export_names(sections, d):
    """{rva: demangled_export_name} from the PE export table."""
    pe = struct.unpack_from("<I", d, 0x3C)[0]
    exp_rva, _sz = struct.unpack_from("<II", d, pe + 24 + 112)
    if not exp_rva:
        return {}
    o = rva_to_off(sections, exp_rva)
    if o is None:
        return {}
    nfun, nnames = struct.unpack_from("<II", d, o + 20)
    afun, anames, _aord = struct.unpack_from("<III", d, o + 28)
    fo = rva_to_off(sections, afun)
    no = rva_to_off(sections, anames)
    if fo is None or no is None:
        return {}
    out = {}
    for i in range(min(nnames, nfun)):
        nr = struct.unpack_from("<I", d, no + i * 4)[0]
        so = rva_to_off(sections, nr)
        if so is None:
            continue
        e = d.find(b"\0", so)
        name = d[so:e].decode("ascii", "replace")
        rva = struct.unpack_from("<I", d, fo + i * 4)[0]
        if name and rva:
            out.setdefault(rva, demangle(name))
    return out


def demangle_rtti(n: str) -> str | None:
    """`.?AVCCSPlayerPawn@@` -> `CCSPlayerPawn`; templates/garbage -> None."""
    if not n:
        return None
    s = n
    if s.startswith(".?A"):
        s = s[3:]
    if "@@" in s:
        s = s.split("@@")[0]
    if s[:1] in "VU":
        s = s[1:]
    return s if CLEAN_IDENT.fullmatch(s) else None


def vtable_names(mod: str):
    """{rva: name} from interfaces/vtables.json — recovered method names and
    demangled RTTI class::vfunc_<index>. Ambiguous slots (2+ different names)
    are dropped."""
    if not VTABLES.exists():
        return {}
    doc = json.loads(VTABLES.read_text(encoding="utf-8"))
    classes = doc.get("modules", {}).get(mod, {})
    cand: dict[int, set[str]] = {}
    for _t, info in classes.items():
        if not isinstance(info, dict):
            continue
        cls = demangle_rtti(info.get("rtti_class") or "")
        for m in info.get("methods", []):
            r = m.get("rva")
            nm = m.get("name") or ""
            if r is None:
                continue
            # a genuinely recovered method name (not a class::vfunc placeholder)
            if nm and "vfunc_" not in nm and not nm.startswith("."):
                cand.setdefault(r, set()).add(nm.split("::")[-1])
            elif cls:
                cand.setdefault(r, set()).add(f"{cls}::vfunc_{m.get('index', 0)}")
    return {r: next(iter(v)) for r, v in cand.items() if len(v) == 1}


def string_xref_names(sections, d, starts):
    """{rva: identifier_string} where a `.rdata` identifier-like string is
    referenced by exactly one function via `lea r,[rip+disp32]`. Weak evidence,
    applied last; identifiers that look like noise are filtered out."""
    strs: dict[int, str] = {}
    for nm, va, vsz, raw, rsz in sections:
        if ".rdata" not in nm:
            continue
        blob = d[raw : raw + rsz]
        for m in re.finditer(rb"[ -~]{6,80}", blob):
            s = m.group()
            if IDENT.match(s):
                strs[va + m.start()] = s.decode("ascii")
    if not strs:
        return {}

    def owner(rva):
        i = bisect.bisect_right(starts, rva) - 1
        return starts[i] if i >= 0 else None

    refs: dict[int, set[int]] = {}
    for nm, va, vsz, raw, rsz in sections:
        if nm != ".text":
            continue
        t = d[raw : raw + rsz]
        i, n = 0, len(t)
        while i < n - 6:
            rex = t[i]
            if rex in (0x48, 0x4C) and t[i + 1] == 0x8D and (t[i + 2] & 0xC7) == 0x05:
                disp = struct.unpack_from("<i", t, i + 3)[0]
                target = va + i + 7 + disp
                if target in strs:
                    f = owner(va + i)
                    if f is not None:
                        refs.setdefault(target, set()).add(f)
                i += 7
                continue
            if t[i] == 0x8D and (t[i + 1] & 0xC7) == 0x05:
                disp = struct.unpack_from("<i", t, i + 2)[0]
                target = va + i + 6 + disp
                if target in strs:
                    f = owner(va + i)
                    if f is not None:
                        refs.setdefault(target, set()).add(f)
                i += 6
                continue
            i += 1
    out = {}
    for sr, fs in refs.items():
        if len(fs) != 1:
            continue
        name = strs[sr]
        # filter noise: require a lowercase letter (drops "AABB"/"NULL"/"IDA")
        if not re.search(r"[a-z]", name):
            continue
        out[next(iter(fs))] = name
    return out


def main() -> int:
    if not PATTERNS.exists():
        print(f"[gen_functions] missing {PATTERNS}", file=sys.stderr)
        return 1
    pat = json.loads(PATTERNS.read_text(encoding="utf-8"))

    modules: dict[str, dict] = {}
    total = 0
    stats = {"pattern": 0, "export": 0, "vtable": 0, "string": 0}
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
        base, fns, sections, d = res
        starts = [r for r, _ in fns]

        # name sources, applied in priority order via setdefault
        names: dict[int, str] = {}
        for h in pat.get("patterns", []):
            if h.get("module", "").lower() != mod.lower():
                continue
            rva = h.get("rva")
            if rva is not None:
                names.setdefault(int(rva), h["name"])
        pcount = len(names)

        for rva, nm in export_names(sections, d).items():
            names.setdefault(rva, nm)
        ecount = len(names) - pcount

        for rva, nm in vtable_names(mod).items():
            names.setdefault(rva, nm)
        vcount = len(names) - pcount - ecount

        for rva, nm in string_xref_names(pe_sections(d), d, starts).items():
            names.setdefault(rva, nm)
        scount = len(names) - pcount - ecount - vcount

        stats["pattern"] += pcount
        stats["export"] += ecount
        stats["vtable"] += vcount
        stats["string"] += scount

        rows = []
        for rva, size in fns:
            row = {"r": rva, "s": size}
            nm = names.get(rva)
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
        print(f"[gen_functions] {mod}: {len(rows)} functions ({named_n} named) "
              f"[pat={pcount} exp={ecount} vt={vcount} str={scount}]")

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
    print(f"[gen_functions] wrote {OUT} ({mb:.1f} MB, total={total}, named={out['named_total']}) "
          f"sources={stats}")
    if missing:
        print(f"[gen_functions] missing on disk: {missing}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
