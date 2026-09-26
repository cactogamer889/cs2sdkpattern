# -*- coding: utf-8 -*-
"""Rebuild the 'site structure' report (used by the agent to orient)."""
import os

SITE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site")


def walk(root, skip=(".next", "node_modules", ".git")):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip]
        for f in sorted(filenames):
            p = os.path.join(dirpath, f)
            rel = os.path.relpath(p, root)
            yield rel, os.path.getsize(p)


for rel, size in walk(SITE):
    print("%9d  %s" % (size, rel))
