import struct, sys
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

PATH = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll"
data = open(PATH, 'rb').read()

e_lfanew = struct.unpack_from('<I', data, 0x3C)[0]
nsec = struct.unpack_from('<H', data, e_lfanew + 6)[0]
optsz = struct.unpack_from('<H', data, e_lfanew + 20)[0]
opt_off = e_lfanew + 24
imagebase = struct.unpack_from('<Q', data, opt_off + 24)[0]
sect_off = opt_off + optsz
secs = []
for i in range(nsec):
    o = sect_off + i * 40
    name = data[o:o+8].rstrip(b'\0').decode('latin1')
    vsize, va_, rsize, raw = struct.unpack_from('<IIII', data, o + 8)
    chars = struct.unpack_from('<I', data, o + 36)[0]
    secs.append(dict(name=name, vsize=vsize, va=va_, rsize=rsize, raw=raw, chars=chars))

def off2rva(off):
    for s in secs:
        if s['raw'] <= off < s['raw'] + max(s['rsize'], s['vsize']):
            return s['va'] + (off - s['raw'])
    return 0

def rva2off(rva):
    for s in secs:
        if s['va'] <= rva < s['va'] + s['vsize']:
            return s['raw'] + (rva - s['va'])
    return None

def va2off(va_):
    return rva2off(va_ - imagebase)

md = Cs(CS_ARCH_X86, CS_MODE_64)

def dump(start_off, ninsns=60):
    off = start_off
    for _ in range(ninsns):
        got = None
        for ins in md.disasm(data[off:off + 15], off):
            if ins.address != off: continue
            got = ins; break
        if got is None:
            print("0x%X  %s  <INVALID>" % (off, data[off:off+8].hex(' ')))
            off += 1
            continue
        ba = data[got.address:got.address + got.size]
        mark = ""
        if 'rip' in got.op_str:
            m = None
            for i, b in enumerate(ba):
                if (b & 0xC7) == 0x05 and i + 5 <= len(ba):
                    m = struct.unpack_from('<i', ba, i + 1)[0]
                    break
            if m is not None:
                tgt = imagebase + off2rva(got.address + got.size) + m
                to = va2off(tgt)
                txt = ''
                if to and 0 <= to < len(data):
                    seg = data[to:to+48].split(b'\0')[0]
                    if all(32 <= c < 127 for c in seg) and len(seg) > 2:
                        txt = ' ; "%s"' % seg.decode()
                mark = "  ; ->0x%X%s" % (tgt, txt)
        print("0x%X: %-28s %s %s%s" % (got.address, ba.hex(' '), got.mnemonic, got.op_str, mark))
        off += got.size

if __name__ == '__main__':
    st = int(sys.argv[1], 16)
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    dump(st, n)
