# -*- coding: utf-8 -*-
"""Show raw source + scan result for specific pattern entries."""
import argparse
import re
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_patterns import load_db, module_path, Mod, scan  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("names", nargs="+")
ap.add_argument("--src", action="store_true")
a = ap.parse_args()

db = {e["name"]: e for e in load_db()}
cache = {}
for n in a.names:
    e = db.get(n)
    if not e:
        print("%-50s NOT IN DB" % n)
        continue
    print("=== %s (%s line %d) ===" % (n, e["module"], e["line"]))
    print("    kind=%s rel_off=%s extra=%d" % (e["kind"], e["rel_off"], e["extra_off"]))
    print("    needle=%s" % e["needle"])
    if a.src:
        src = open("src/patterns/database.rs", encoding="utf-8", errors="replace").read()
        lines = src.splitlines()
        lo, hi = max(0, e["line"] - 10), min(len(lines), e["line"] + 8)
        for i in range(lo, hi):
            print("    %5d| %s" % (i + 1, lines[i]))
    p = module_path(e["module"])
    if p is None:
        print("    MODULE MISSING")
        continue
    cache.setdefault(p, Mod(p))
    try:
        res, n2 = scan(cache[p], e["needle"], e["kind"], e["rel_off"], e["extra_off"])
        print("    -> raw=%s rva=%s matches=%d"
              % (hex(res[0]) if res[0] is not None else None,
                 hex(res[1]) if res[1] is not None else None, n2))
    except Exception as ex:
        print("    -> ERROR %s: %s" % (type(ex).__name__, ex))
    print()
