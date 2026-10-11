# -*- coding: utf-8 -*-
"""Faithful Python port of src/patterns/mod.rs scan semantics.

Scans every Pattern entry in src/patterns/database.rs against the local
on-disk modules and reports found / missing / ambiguous.

    python tools/validate_patterns.py            # full report
    python tools/validate_patterns.py --missing  # only missing
"""
import argparse
import os
import re
import struct

ROOTS = [
    r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64",
    r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64",
    # Steam client runtime modules (steamclient64.dll, tier0_s64.dll) live in
    # the Steam root, not the CS2 game dirs.
    r"C:\Program Files (x86)\Steam",
]

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(REPO, "src", "patterns", "database.rs")


class Mod:
    """Minimal PE image with .text / .rdata virtual views."""

    def __init__(self, path):
        with open(path, "rb") as f:
            self.raw = f.read()
        e = struct.unpack_from("<I", self.raw, 0x3C)[0]
        coff = e + 4
        nsec = struct.unpack_from("<H", self.raw, coff + 2)[0]
        optsz = struct.unpack_from("<H", self.raw, coff + 16)[0]
        opt = coff + 20
        size_of_image = struct.unpack_from("<I", self.raw, opt + 56)[0]
        sec = opt + optsz
        secs = []
        for i in range(nsec):
            off = sec + i * 40
            name = self.raw[off:off + 8].rstrip(b"\0").decode("ascii", "replace")
            vsize, va, rawsz, rawptr = struct.unpack_from("<IIII", self.raw, off + 8)
            secs.append((name, va, vsize, rawsz, rawptr))
        img = bytearray(size_of_image)
        for _name, va, _vsize, rawsz, rawptr in secs:
            if rawsz:
                end = min(rawsz, len(self.raw) - rawptr, size_of_image - va)
                img[va:va + end] = self.raw[rawptr:rawptr + end]
        self.image = bytes(img)
        self.base = 0x180000000
        self.text = self._sec(secs, ".text", self.image)
        self.rdata = self._sec(secs, ".rdata", self.image)

    @staticmethod
    def _sec(secs, want, image):
        for name, va, vsize, _rawsz, _rawptr in secs:
            if name == want:
                lo = va
                return lo, image[lo:min(va + vsize, len(image))]
        return 0, b""


def parse_ida(pat):
    b, m = [], []
    for tok in pat.split():
        if tok in ("?", "??"):
            b.append(0)
            m.append(False)
        elif len(tok) == 2:
            b.append(int(tok, 16))
            m.append(True)
        else:
            raise ValueError("bad token %r" % tok)
    if not b:
        raise ValueError("empty")
    return bytes(b), m


_RX = {}


def _rx(b, m):
    key = (bytes(b), bytes(1 if x else 0 for x in m))
    if key not in _RX:
        parts = [r"\x%02x" % b[i] if m[i] else r"[\s\S]" for i in range(len(b))]
        _RX[key] = re.compile(b"(?=(" + "".join(parts).encode() + b"))")
    return _RX[key]


def find_all(hay, b, m):
    if len(hay) < len(b):
        return []
    return [mm.start() for mm in _rx(b, m).finditer(hay)]


def find_first(hay, b, m):
    if len(hay) < len(b):
        return None
    mm = _rx(b, m).search(hay)
    return mm.start() if mm else None


def resolve(mod, kind, rel_off, extra_off, match_rva):
    match_va = mod.base + match_rva
    if kind == "none":
        return match_rva, match_va + extra_off
    idx = match_rva + rel_off
    if idx + 4 > len(mod.image):
        raise ValueError("disp32 out of image")
    disp = int.from_bytes(mod.image[idx:idx + 4], "little", signed=True)
    target_va = match_va + rel_off + 4 + disp + extra_off
    return target_va - mod.base, target_va


def scan(mod, needle, kind, rel_off, extra_off):
    """Returns ((raw_match, resolved_rva_or_None), distinct_match_count)."""
    b, m = parse_ida(needle)
    tlo, tbytes = mod.text
    raws = [tlo + o for o in find_all(tbytes, b, m)]
    matches = len(raws)
    off = raws[0] if raws else None

    if len(raws) > 1 and kind != "none":
        targets = set()
        for r in raws:
            try:
                tr, _ = resolve(mod, kind, rel_off, extra_off, r)
                targets.add(tr)
            except ValueError:
                pass
        if targets:
            matches = len(targets)

    if off is None and mod.rdata:
        rlo, rbytes = mod.rdata
        o = find_first(rbytes, b, m)
        if o is not None:
            off, matches = rlo + o, 1

    if off is None:
        o = find_first(mod.image, b, m)
        if o is not None:
            off, matches = o, 1

    if off is None:
        return (None, None), 0
    try:
        rrva, _ = resolve(mod, kind, rel_off, extra_off, off)
    except ValueError:
        rrva = None
    return (off, rrva), matches


_FIELD = re.compile(
    r'\b(name|module|needle|resolve|extra_off):\s*'
    r'("(?:[^"\\]|\\.)*"|[A-Za-z0-9_:]+(?:\s*\{\s*rel_off:\s*\d+\s*\})?|(-?\d+))'
)


def load_db(path=None):
    src = open(path or DB, encoding="utf-8", errors="replace").read()
    out = []
    for m in re.finditer(r"\bPattern\s*\{", src):
        start, depth, i = m.end(), 1, m.end()
        while i < len(src) and depth:
            c = src[i]
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
            elif c == '"':
                i += 1
                while i < len(src) and src[i] != '"':
                    i += 2 if src[i] == "\\" else 1
            i += 1
        body = src[start:i - 1]
        fields = {}
        for fm in _FIELD.finditer(body):
            fields.setdefault(fm.group(1), fm.group(2))
        if not {"name", "module", "needle", "resolve", "extra_off"} <= set(fields):
            continue
        kind = fields["resolve"]
        rel = re.search(r"rel_off:\s*(\d+)", kind)
        if rel:
            rel_off = int(rel.group(1))
            core = kind.split("{")[0].strip()
        else:
            cm = re.match(r"^(?:NONE|REL32_(\d+)|RIPREL_(\d+))$", kind)
            if cm:
                rel_off = int(cm.group(1) or cm.group(2) or 0)
                core = "ResolveKind::Rel32" if cm.group(1) else (
                    "ResolveKind::RipRel" if cm.group(2) else "NONE")
            else:
                rel_off, core = 0, kind
        if core.startswith(("ResolveKind::RipRel", "RIPREL")):
            k = "riprel"
        elif core.startswith(("ResolveKind::Rel32", "REL32")):
            k = "rel32"
        else:
            k = "none"
        out.append(dict(name=fields["name"][1:-1], module=fields["module"][1:-1],
                        needle=fields["needle"][1:-1], kind=k, rel_off=rel_off,
                        extra_off=int(fields["extra_off"]),
                        line=src[:m.start()].count("\n") + 1))
    return out


def module_path(mod_name):
    for r in ROOTS:
        p = os.path.join(r, mod_name)
        if os.path.exists(p):
            return p
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--missing", action="store_true")
    ap.add_argument("--module")
    ap.add_argument("--name")
    ap.add_argument("--ambiguous", action="store_true")
    a = ap.parse_args()

    db = load_db()
    cache, missing, ambiguous, found = {}, [], [], []
    for e in db:
        if a.module and e["module"] != a.module:
            continue
        if a.name and e["name"] != a.name:
            continue
        p = module_path(e["module"])
        if p is None:
            missing.append((e, "module file not found"))
            continue
        cache.setdefault(p, Mod(p))
        res, n = scan(cache[p], e["needle"], e["kind"], e["rel_off"], e["extra_off"])
        if res[0] is None:
            missing.append((e, "not found"))
        else:
            found.append((e, res, n))
            if n > 1:
                ambiguous.append((e, res, n))

    print("entries=%d found=%d missing=%d ambiguous=%d"
          % (len(db), len(found), len(missing), len(ambiguous)))
    if not a.ambiguous:
        print("\n--- MISSING (%d) ---" % len(missing))
        for e, why in sorted(missing, key=lambda x: x[0]["name"]):
            print("  %-52s %-22s line=%d  %s" % (e["name"], e["module"], e["line"], why))
    if not a.missing:
        print("\n--- AMBIGUOUS (%d) ---" % len(ambiguous))
        for e, res, n in sorted(ambiguous, key=lambda x: -x[2]):
            print("  %-52s %-22s n=%-4d raw=%X rva=%s line=%d"
                  % (e["name"], e["module"], n, res[0],
                     ("%X" % res[1]) if res[1] is not None else "-", e["line"]))


if __name__ == "__main__":
    main()
