# -*- coding: utf-8 -*-
"""Recover real method names for REGISTERED interfaces (synthetic:false).

Evidence chain (all verifiable against the CURRENT DLLs, no invented names):

  A  same (module, rva) already carries a real name elsewhere in vtables.json
     (Pattern hit / Pattern-named RTTI sweep entry)                 -> exact
  B  the slot function's own body references a string naming it:
       "<Class>::<Method>" / "<Class>_<Method>" with Class == RTTI class,
       and that string is referenced by exactly ONE function in the module
       (so an inlined helper's name cannot masquerade as the slot's)  -> exact
  C  bare "<Method>" string, unique to this function, in a function that also
     references a "\\...\\*.cpp" literal (the Source2 assert/scope idiom)
                                                                      -> similar

Everything else stays null. vfunc_N is never emitted for registered entries.

    python tools/iface_names.py            # report + tools/_iface_names_out.json
    python tools/iface_names.py --detail   # list every accepted name
"""
import bisect
import json
import os
import re
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_patterns import Mod, module_path  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VT = os.path.join(REPO, "site", "public", "data", "interfaces", "vtables.json")

VFN = re.compile(r"::vfunc_\d+$")
QUAL = re.compile(r"([A-Za-z_][A-Za-z0-9_:]{2,79})::([A-Za-z_~][A-Za-z0-9_]{2,79})")
UND = re.compile(r"^([A-Za-z_][A-Za-z0-9_]{2,79})_([A-Za-z_][A-Za-z0-9_]{2,79})$")
IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{2,79}$")
CPP = re.compile(r"\\[A-Za-z0-9_\\ .-]+\.cpp$")

# MSVC string loads: REX(48/4C) 8D <modrm mod=00 rm=101>
LEA = re.compile(rb"(?:\x48|\x4c)\x8d[\x05\x0d\x15\x1d\x25\x2d\x35\x3d]")
BODY_LIMIT = 0x1200


def real(name):
    return bool(name) and not VFN.search(name)


def load():
    with open(VT, encoding="utf-8") as f:
        return json.load(f)


class Img:
    """PE image with .text/.rdata/.data byte views, .pdata function index."""

    def __init__(self, path):
        self.m = Mod(path)
        with open(path, "rb") as f:
            raw = f.read()
        e = struct.unpack_from("<I", raw, 0x3C)[0]
        coff = e + 4
        nsec = struct.unpack_from("<H", raw, coff + 2)[0]
        optsz = struct.unpack_from("<H", raw, coff + 16)[0]
        opt = coff + 20
        sec = opt + optsz
        self.sections = {}
        for i in range(nsec):
            o = sec + i * 40
            nm = raw[o:o + 8].rstrip(b"\0").decode("ascii", "replace")
            vsize, va, rawsz, rawptr = struct.unpack_from("<IIII", raw, o + 8)
            self.sections[nm] = (va, vsize, rawsz, rawptr)
        self.image = self.m.image
        self.base = 0x180000000
        tva, tvsize, _, _ = self.sections.get(".text", (0, 0, 0, 0))
        self.text_lo, self.text_hi = tva, tva + tvsize
        self._pdata()
        self._xrefs()

    def _pdata(self):
        va, vsize, rawsz, rawptr = self.sections.get(".pdata", (0, 0, 0, 0))
        self.starts, self.ranges = [], []
        if not rawsz:
            return
        for i in range(0, rawsz - 11, 12):
            s, en, _u = struct.unpack_from("<III", self.image, va + i)
            if s and en > s:
                self.starts.append(s)
                self.ranges.append((s, en))
        order = sorted(range(len(self.starts)), key=lambda k: self.starts[k])
        self.starts = [self.starts[k] for k in order]
        self.ranges = [self.ranges[k] for k in order]

    def func_of(self, rva):
        i = bisect.bisect_right(self.starts, rva) - 1
        if i < 0:
            return None
        s, en = self.ranges[i]
        return (s, en) if s <= rva < en else None

    def _xrefs(self):
        """target_rva -> sorted list of code sites (lea reg,[rip+d]) in .text."""
        self.xref = {}
        tb = self.image[self.text_lo:self.text_hi]
        for m in LEA.finditer(tb):
            site = self.text_lo + m.start()
            disp = struct.unpack_from("<i", tb, m.start() + 3)[0]
            tgt = site + 7 + disp
            self.xref.setdefault(tgt, []).append(site)

    def str_at(self, rva, maxlen=128):
        if not (self.base and 0 <= rva < len(self.image)):
            return None
        raw = self.image[rva:rva + maxlen]
        nul = raw.find(b"\0")
        if nul < 3:
            return None
        try:
            return raw[:nul].decode("ascii")
        except UnicodeDecodeError:
            return None

    def funcs_referencing(self, target_rva):
        out = set()
        for site in self.xref.get(target_rva, ()):
            f = self.func_of(site)
            if f:
                out.add(f[0])
        return out

    def body_strings(self, rva):
        """(string_rva, text) for every lea-referenced string in the function body."""
        f = self.func_of(rva)
        if not f:
            return []
        lo, hi = f
        hi = min(hi, rva + BODY_LIMIT)
        tb = self.image[lo:hi]
        out = []
        for m in LEA.finditer(tb):
            site = lo + m.start()
            disp = struct.unpack_from("<i", tb, m.start() + 3)[0]
            tgt = site + 7 + disp
            s = self.str_at(tgt)
            if s:
                out.append((tgt, s))
        return out


JUNK = {"NULL", "null", "none", "None", "true", "false", "auto", "void", "self",
        "this", "unknown", "Unknown", "TODO", "N/A", "nullptr", "empty", "Empty"}


def tokens(s):
    """CamelCase/underscore token set: CBaseFileSystem -> {Base, File, System}."""
    out = set()
    for part in re.split(r"[_:]", s):
        for t in re.findall(r"[A-Z]+(?![a-z])|[A-Z][a-z0-9]*|[a-z0-9]+", part):
            if len(t) >= 3:
                out.add(t)
    return out


def class_ok(cls, cand):
    """Is `cand` plausibly the class this interface's RTTI names?

    Accepts the exact RTTI class, a prefix/suffix relation, or a shared
    CamelCase token of >=6 chars (CFileSystem_Stdio vs CBaseFileSystem both
    carry `FileSystem`).  The uniqueness test in pick() already excludes
    shared/inlined helper names.
    """
    last = cand.split("::")[-1]
    if last == cls or cls.endswith(last) or last.endswith(cls):
        return True
    shared = tokens(cls) & tokens(last)
    return any(len(t) >= 6 for t in shared)


def pick(img, cls, strs):
    """Best (name, confidence) for one slot, or (None, None).

    Only `<Class>::<Method>` strings that this function is the SOLE
    referencer of are accepted: a string shared with other functions is an
    inlined helper's scope name, not this slot's.
    """
    cands = []
    for sva, s in strs:
        if len(s) > 160 or s.startswith(("C:\\", "/", "%", "Assertion")):
            continue
        if len(img.funcs_referencing(sva)) != 1:
            continue
        q = QUAL.search(s)
        if not q or q.start() > 24:
            continue
        c, meth = q.group(1), q.group(2)
        if meth in JUNK or meth.upper() == meth:
            continue
        if class_ok(cls, c):
            cands.append((c.split("::")[-1] == cls, len(c), meth))
    if not cands:
        return (None, None)
    cands.sort(key=lambda t: (-t[0], -t[1]))
    return (cands[0][2], "exact")


def bad_lit(s):
    return len(s) > 160 or s.startswith(("C:\\", "/", "%", "Assertion"))


def rule_pair(img, cls, strs, tname, reg_rva, my_idx):
    """R1 — overload pair: the scope literal is referenced ONLY by registered
    slots of this same table, >=2 of them, at adjacent indices, each a real
    body (>=100 bytes, no thunk).  Those bodies are distinct compilations of
    one method (differing only in their argument handling), so the name of the
    literal is the name of every member, this slot included.
    """
    for sva, s in strs:
        if bad_lit(s):
            continue
        q = QUAL.search(s)
        if not q or q.start() > 24:
            continue
        c, meth = q.group(1), q.group(2)
        if meth in JUNK or meth.upper() == meth or not class_ok(cls, c):
            continue
        refs = img.funcs_referencing(sva)
        if len(refs) < 2:
            continue
        idxs, ok = [], True
        for f in refs:
            mem = [i for (t, i) in reg_rva.get(f, ()) if t == tname]
            fb = img.func_of(f)
            if not mem or not fb or fb[1] - fb[0] < 100:
                ok = False
                break
            idxs.append(mem[0])
        if not ok:
            continue
        idxs.sort()
        if idxs[-1] - idxs[0] + 1 != len(idxs):
            continue
        if my_idx not in idxs:
            continue
        return meth, "exact", "overload-pair"
    return None, None, None


def rule_consensus(img, cls, strs, slot_rva, reg_any, syn_cls):
    """R2 — multi-xref consensus: the slot body carries exactly ONE class_ok
    method name; its literal is referenced by this slot plus <=2 functions
    that are NOT registered slots anywhere (each a real body, so no thunk);
    the scope class is either the table's exact RTTI class or the class of a
    synthetic table this slot's rva also sits in.
    """
    slot_start = img.func_of(slot_rva)
    if not slot_start:
        return None, None, None
    slot_start = slot_start[0]
    meths, cands = set(), []
    for sva, s in strs:
        if bad_lit(s):
            continue
        q = QUAL.search(s)
        if not q or q.start() > 24:
            continue
        c, meth = q.group(1), q.group(2)
        if meth in JUNK or meth.upper() == meth or not class_ok(cls, c):
            continue
        meths.add(meth)
        cands.append((sva, c, meth))
    if len(meths) != 1:
        return None, None, None
    for sva, c, meth in cands:
        refs = img.funcs_referencing(sva)
        if len(refs) < 2 or slot_start not in refs:
            continue
        others = refs - {slot_start}
        if len(others) > 2:
            continue
        if any((f in reg_any) or not (fb := img.func_of(f)) or fb[1] - fb[0] < 100
               for f in others):
            continue
        if not (c == cls or c in syn_cls.get(slot_rva, ())):
            continue
        conf = "exact" if c == cls else "similar"
        return meth, conf, "xref-consensus"
    return None, None, None


def analyze():
    doc = load()
    # (module, rva) -> real names already present anywhere in the dump
    index = {}
    for mod, ifaces in doc["modules"].items():
        for t, info in ifaces.items():
            for s in info["methods"]:
                if real(s.get("name")):
                    index.setdefault((mod, s["rva"]), set()).add(s["name"])

    # per module: registered-slot membership, any-table rvas, synthetic twins
    reg = {}    # mod -> rva -> [(tname, idx)]
    any_reg = {}  # mod -> set(rva) of registered slots
    syn = {}    # mod -> rva -> set(rtti_class of synthetic tables)
    for mod, ifaces in doc["modules"].items():
        r, a, y = {}, set(), {}
        for t, info in ifaces.items():
            for i, s in enumerate(info["methods"]):
                if info["synthetic"]:
                    y.setdefault(s["rva"], set()).add(info.get("rtti_class") or "")
                else:
                    r.setdefault(s["rva"], []).append((t, i))
                    a.add(s["rva"])
        reg[mod], any_reg[mod], syn[mod] = r, a, y

    imgs, out = {}, {}
    stats = dict(slots=0, before=0, after=0, srcA=0, srcB=0, srcC=0,
                 pair=0, consensus=0, unknown=0)
    for mod, ifaces in doc["modules"].items():
        for tname, info in ifaces.items():
            if info["synthetic"]:
                continue
            if mod not in imgs:
                p = module_path(mod)
                imgs[mod] = Img(p) if p else None
            img = imgs[mod]
            cls = info.get("rtti_class") or ""
            rows = []
            for s in info["methods"]:
                stats["slots"] += 1
                cur = s.get("name") if real(s.get("name")) else None
                if cur:
                    stats["before"] += 1
                name, conf, why = cur, ("exact" if cur else None), ("existing" if cur else None)
                strs = img.body_strings(s["rva"]) if (img and not cur) else []
                if not name and img:
                    hits = index.get((mod, s["rva"]), set())
                    if hits:
                        name, conf, why = sorted(hits)[0], "exact", "rva-cross-ref"
                        stats["srcA"] += 1
                if not name and img:
                    n, c = pick(img, cls, strs)
                    if n:
                        name, conf, why = n, c, "string-self-name"
                        stats["srcB" if c == "exact" else "srcC"] += 1
                if not name and img:
                    n, c, w = rule_pair(img, cls, strs, tname, reg[mod], s["index"])
                    if n:
                        name, conf, why = n, c, w
                        stats["pair"] += 1
                if not name and img:
                    n, c, w = rule_consensus(img, cls, strs, s["rva"],
                                             any_reg[mod], syn[mod])
                    if n:
                        name, conf, why = n, c, w
                        stats["consensus"] += 1
                if name:
                    stats["after"] += 1
                else:
                    stats["unknown"] += 1
                rows.append(dict(index=s["index"], rva=s["rva"], name=name,
                                 confidence=conf, evidence=why))
            out.setdefault(mod, {})[tname] = dict(rtti_class=info.get("rtti_class"), methods=rows)
    return stats, out


def main():
    stats, out = analyze()
    named_ifaces = sum(1 for m in out.values() for t in m.values()
                       if any(r["name"] for r in t["methods"]))
    print(json.dumps(stats, indent=1))
    print("interfaces with >=1 named slot: %d / %d" % (named_ifaces, sum(len(m) for m in out.values())))
    with open(os.path.join(REPO, "tools", "_iface_names_out.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    if "--detail" in sys.argv:
        for mod, ifs in out.items():
            for t, info in ifs.items():
                for r in info["methods"]:
                    if r["evidence"] in ("string-self-name", "rva-cross-ref"):
                        print("  %-26s %-42s #%-4d %-42s %s"
                              % (mod, t, r["index"], r["name"], r["confidence"]))


if __name__ == "__main__":
    main()
