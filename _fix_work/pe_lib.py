import struct, re, os, pickle, sys
import numpy as np

DLL = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll"

def load_pe(path=DLL):
    data = open(path, 'rb').read()
    e = struct.unpack_from('<I', data, 0x3C)[0]
    assert data[e:e+4] == b'PE\0\0', 'not PE'
    coff = e + 4
    nsec, = struct.unpack_from('<H', data, coff + 2)
    optsz, = struct.unpack_from('<H', data, coff + 16)
    opt = coff + 20
    magic, = struct.unpack_from('<H', data, opt)
    assert magic == 0x20b, 'not PE32+'
    imagebase, = struct.unpack_from('<Q', data, opt + 24)
    sizeof_image, = struct.unpack_from('<I', data, opt + 56)
    sizeof_headers, = struct.unpack_from('<I', data, opt + 60)
    num_dd, = struct.unpack_from('<I', data, opt + 108)
    dd_rva, dd_size = (0, 0)
    if num_dd > 3:
        dd_rva, dd_size = struct.unpack_from('<II', data, opt + 112 + 3 * 8)
    sects = []
    so = opt + optsz
    for i in range(nsec):
        off = so + i * 40
        name = data[off:off+8].split(b'\0', 1)[0].decode('latin1')
        vsize, va, rawsize, rawptr = struct.unpack_from('<IIII', data, off + 8)
        sects.append(dict(name=name, va=va, vsize=vsize, rawsize=rawsize, rawptr=rawptr))
    # build mapped image like the dumper's read_raw(base, SizeOfImage)
    img = bytearray(sizeof_image)
    hdr = min(sizeof_headers, len(data), sizeof_image)
    img[:hdr] = data[:hdr]
    for s in sects:
        n = min(s['rawsize'], max(0, sizeof_image - s['va']))
        if n > 0:
            img[s['va']:s['va']+n] = data[s['rawptr']:s['rawptr']+n]
    return bytes(img), imagebase, sects, dd_rva, dd_size

def sect(sects, name):
    for s in sects:
        if s['name'] == name:
            return s
    return None

def parse_pattern(p):
    b = bytearray(); m = bytearray()
    for tok in p.split():
        if tok in ('?', '??'):
            b.append(0); m.append(False)
        else:
            b.append(int(tok, 16)); m.append(True)
    return bytes(b), bytes(m)

def to_regex(p):
    b, m = parse_pattern(p)
    parts = []
    i = 0
    n = len(b)
    while i < n:
        if m[i]:
            j = i
            while j < n and m[j]:
                j += 1
            parts.append(re.escape(b[i:j]))
            i = j
        else:
            j = i
            while j < n and not m[j]:
                j += 1
            parts.append(b'.' * (j - i))
            i = j
    return re.compile(b'(?=' + b''.join(parts) + b')', re.DOTALL)

def scan_text(text, text_rva, p, cap=None):
    """Project semantics: overlapping matches inside .text window; returns RVAs."""
    rx = to_regex(p)
    out = []
    for mo in rx.finditer(text):
        out.append(text_rva + mo.start())
        if cap and len(out) >= cap:
            break
    return out

class Pdata:
    def __init__(self, img, dd_rva, dd_size):
        ents = []
        raw = img[dd_rva:dd_rva+dd_size]
        for i in range(0, len(raw) - 11, 12):
            b, e, u = struct.unpack_from('<III', raw, i)
            ents.append((b, e, u))
        self.ents = sorted(ents)
        self.begins = [e[0] for e in self.ents]
    def fn_of(self, rva):
        i = np.searchsorted(self.begins, rva, side='right') - 1
        if i >= 0:
            b, e, u = self.ents[i]
            if b <= rva < e:
                return b, e
        return None
    def bounds(self, begin):
        for b, e, u in self.ents:
            if b == begin:
                return b, e
        return None

# ---------- analysis helpers ----------

def disasm(img, begin, end, md=None):
    if md is None:
        from capstone import Cs, CS_ARCH_X86, CS_MODE_64
        md = Cs(CS_ARCH_X86, CS_MODE_64)
        md.detail = False
    code = img[begin:end]
    return list(md.disasm(code, begin))  # base = RVA, so rip targets are RVAs

def rip_target(insn):
    # parse '[rip + 0xNNN]' / '[rip - 0xNNN]' from op_str
    m = re.search(r'\[rip\s*([-+])\s*0x([0-9a-f]+)\]', insn.op_str)
    if not m:
        return None
    v = int(m.group(2), 16)
    if m.group(1) == '-':
        v = -v
    return insn.address + insn.size + v

def cstr(img, rva, maxlen=200):
    try:
        end = img.index(b'\x00', rva, rva + maxlen)
    except ValueError:
        return None
    raw = img[rva:end]
    if not raw:
        return ''
    try:
        return raw.decode('ascii')
    except UnicodeDecodeError:
        return None

def callers_of(text, text_rva, targets, img_len):
    """Raw E8 rel32 scan: target -> list of call-site RVAs. Negligible false positives."""
    from collections import defaultdict
    tset = set(targets)
    res = defaultdict(list)
    arr = np.frombuffer(text, dtype=np.uint8)
    pos = np.flatnonzero(arr == 0xE8)
    # unpack disp32 at pos+1 (guard bounds)
    pos = pos[pos + 5 <= len(text)]
    if len(pos) == 0:
        return res
    # vectorized le32 read at pos+1
    u8 = arr
    d = (u8[pos+1].astype(np.int64) | (u8[pos+2].astype(np.int64) << 8) |
         (u8[pos+3].astype(np.int64) << 16) | (u8[pos+4].astype(np.int64) << 24))
    d = np.where(d >= 0x80000000, d - 0x100000000, d)
    site = text_rva + pos
    tgt = site + 5 + d
    for t, s in zip(tgt.tolist(), site.tolist()):
        if t in tset:
            res[t].append(s)
    return res

def str_xrefs(text, text_rva, s_rva, maxlen=0x10000000):
    """Find .text positions where a rip-rel disp32 resolves to s_rva.
    Checks all 4 alignments via numpy; expected false positives ~0."""
    hits = []
    n = len(text)
    for k in range(4):
        m = (n - k) // 4 * 4
        if m <= 0:
            continue
        u = np.frombuffer(text, dtype='<u4', count=m // 4, offset=k)
        pos = np.arange(0, m, 4, dtype=np.int64) + k
        need = s_rva - (text_rva + pos + 4)
        # need as unsigned32 compare
        need_u = need.astype(np.int64) & 0xFFFFFFFF
        idx = np.flatnonzero(u.astype(np.int64) == need_u)
        for i in idx:
            hits.append(text_rva + int(pos[i]) + 4)  # instruction end address
    return sorted(set(hits))
