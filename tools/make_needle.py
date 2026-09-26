# -*- coding: utf-8 -*-
"""Derive a build-stable, unique IDA needle anchored at a known RVA.

Workflow this automates (the thing that keeps breaking every CS2 update):

  1. start from a MASKED structural pattern (every relocatable byte = ??)
  2. grow the concrete tail byte-by-byte from an anchor RVA until .text is unique
  3. greedily re-mask tail bytes so as little as possible stays hardcoded

Examples
  # old needle no longer matches: find where it still lands
  python tools/make_needle.py --module client.dll --probe "<old needle>"

  # derive a new unique needle around a known function start
  python tools/make_needle.py --module client.dll --anchor 0xC8FE0 \
      --base "48 83 EC 28 48 8D 15 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ??" --grow 40

  # same, but also try to wild-card up to --mask bytes of the grown tail
  python tools/make_needle.py --module client.dll --anchor 0xC8FE0 \
      --base "..." --grow 40 --mask 16
"""
import argparse
import sys

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
sys.path.insert(0, __file__.rsplit("\\", 1)[0])
from validate_patterns import Mod, module_path, parse_ida, find_all  # noqa


def hits(text, pat_bytes, pat_mask):
    return find_all(text, pat_bytes, pat_mask)


def grow(text, base_b, base_m, anchor_off, cap):
    """Append concrete bytes after the base until unique. Returns (b, m)."""
    b, m = list(base_b), list(base_m)
    # confirm the base actually sits on the anchor
    for i in range(len(b)):
        if m[i] and text[anchor_off + i] != b[i]:
            return None, None, "base does not match anchor at +%d (want %02X got %02X)" % (
                i, b[i], text[anchor_off + i])
    n = len(b)
    while len(find_all(text, bytes(b), m)) > 1 and n < cap:
        if anchor_off + n >= len(text):
            break
        b.append(text[anchor_off + n])
        m.append(True)
        n += 1
    return bytes(b), m, None


def greedy_mask(text, b, m, anchor_off, base_len, budget):
    """Mask up to `budget` bytes of the grown tail while staying unique."""
    b, m = list(b), list(m)
    i = base_len
    used = 0
    while used < budget and i + 4 <= len(b):
        # only mask full 4-byte relocatable groups
        trial_m = list(m)
        for k in range(4):
            trial_m[i + k] = False
        if len(find_all(text, bytes(b), trial_m)) == 1:
            m = trial_m
            used += 4
        i += 4
    return bytes(b), m, used


def fmt(b, m):
    return " ".join(("??" if not m[i] else "%02X" % b[i]) for i in range(len(b)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--module", required=True)
    ap.add_argument("--probe", help="old needle to test / locate")
    ap.add_argument("--anchor", help="RVA to anchor a new needle at")
    ap.add_argument("--base", help="masked structural pattern sitting on the anchor")
    ap.add_argument("--grow", type=int, default=48, help="max total needle length")
    ap.add_argument("--mask", type=int, default=0, help="bytes of tail to re-wildcard")
    a = ap.parse_args()

    path = module_path(a.module)
    if not path:
        print("module not found: %s" % a.module)
        return 2
    mod = Mod(path)
    text, lo = mod.text[1], mod.text[0]

    if a.probe:
        b, m = parse_ida(a.probe)
        hs = find_all(text, b, m)
        print("probe hits=%d" % len(hs))
        for h in hs[:5]:
            print("  0x%X" % (lo + h))
        # longest concrete prefix that still occurs
        pre = 0
        while pre < len(b) and m[pre]:
            pre += 1
        for take in range(pre, 0, -1):
            hb = bytes(b[:take])
            hm = [True] * take
            if find_all(text, hb, hm):
                print("longest concrete prefix=%d bytes -> %d hit(s)"
                      % (take, len(find_all(text, hb, hm))))
                print("  " + " ".join("%02X" % x for x in hb))
                break
        return 0

    if not a.anchor or not a.base:
        print("--anchor and --base are required unless --probe is used")
        return 2
    anchor = int(a.anchor, 16) if a.anchor.lower().startswith("0x") else int(a.anchor, 0)
    off = anchor - lo
    if not (0 <= off < len(text)):
        print("anchor outside .text")
        return 2
    bb, bm = parse_ida(a.base)
    nb, nm, err = grow(text, bb, bm, off, a.grow)
    if err:
        print("FAIL %s" % err)
        return 1
    n = len(find_all(text, nb, nm))
    print("grown  len=%d hits=%d" % (len(nb), n))
    if a.mask:
        nb, nm, used = greedy_mask(text, nb, nm, off, len(bb), a.mask)
        print("masked %d tail bytes -> len=%d hits=%d"
              % (used, len(nb), len(find_all(text, nb, nm))))
    hs = find_all(text, nb, nm)
    print("hit    0x%X" % (lo + hs[0]) if hs else "hit    none")
    print("needle %s" % fmt(nb, nm))
    return 0


if __name__ == "__main__":
    sys.exit(main())
