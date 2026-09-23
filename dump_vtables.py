"""
Full MSVC RTTI vtable dumper -> site/public/data/interfaces/vtables.json
Source2 puts RTTI type names + COLs + vtable ptrs in .data/.rdata (scans both).
vtable[-1] = _RTTICompleteObjectLocator; COL u32s: off, cdOff, td_rva, self_rva.
TypeDescriptor: u64 pVFTable, u64 spare, name[] at +16.
Slots: consecutive u64 in executable sections.
"""
import struct, os, json, sys

DIRS = [
    r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64',
    r'C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\bin\win64',
]
GAME_MODULES = {
    'client.dll', 'server.dll', 'engine2.dll', 'scenesystem.dll', 'materialsystem2.dll',
    'soundsystem.dll', 'particles.dll', 'networksystem.dll', 'rendersystemdx11.dll',
    'rendersystemvulkan.dll', 'rendersystemempty.dll', 'tier0.dll', 'filesystem_stdio.dll',
    'resourcesystem.dll', 'animationsystem.dll', 'inputsystem.dll', 'schemasystem.dll',
    'panorama.dll', 'panoramauiclient.dll', 'panorama_text_pango.dll', 'worldrenderer.dll',
    'vphysics2.dll', 'matchmaking.dll', 'meshsystem.dll', 'navsystem.dll', 'pulse_system.dll',
    'host.dll', 'vscript.dll', 'physicsbuilder.dll', 'visbuilder.dll', 'scenefilecache.dll',
    'localize.dll', 'phonon.dll', 'steamaudio.dll',
}

def parse_pe(data):
    e_lfanew = struct.unpack_from('<I', data, 0x3C)[0]
    opt_off = e_lfanew + 4 + 20
    imagebase = struct.unpack_from('<Q', data, opt_off + 24)[0]
    nsec = struct.unpack_from('<H', data, e_lfanew + 6)[0]
    size_opt = struct.unpack_from('<H', data, e_lfanew + 20)[0]
    sec_off = opt_off + size_opt
    secs = []
    for i in range(nsec):
        o = sec_off + i * 40
        name = data[o:o+8].rstrip(b'\x00').decode('ascii', 'replace')
        vsz, va, rsz, raw = struct.unpack_from('<IIII', data, o + 8)
        ch = struct.unpack_from('<I', data, o + 36)[0]
        secs.append({'name': name, 'va': va, 'vsz': vsz, 'raw': raw, 'rsz': rsz, 'ch': ch})
    return imagebase, secs

def dump_module(path):
    data = open(path, 'rb').read()
    imagebase, secs = parse_pe(data)
    def exec_rva(rva):
        for s in secs:
            if s['va'] <= rva < s['va'] + s['vsz']:
                return bool(s['ch'] & 0x20000000)
        return False
    # candidate RTTI sections: .data + .rdata
    cand_secs = [s for s in secs if s['name'] in ('.data', '.rdata', '.data0', '.rtti')]
    if not cand_secs:
        cand_secs = secs

    # 1) RTTI mangled names anywhere in cand sections
    names = []
    for s in cand_secs:
        blob = data[s['raw']:s['raw'] + s['rsz']]
        start = 0
        while True:
            i = blob.find(b'.?AV', start)
            if i < 0:
                break
            end = blob.find(b'\x00', i)
            if end < 0 or end - i > 512:
                start = i + 1
                continue
            raw = blob[i:end].decode('ascii', 'replace')
            cls = raw[4:]
            if cls.endswith('@@'):
                cls = cls[:-2]
            if cls and all(c.isalnum() or c in '_$' for c in cls):
                names.append((s, i, cls))
            start = i + 1

    results, seen = [], set()
    for s, i, cls in names:
        name_rva = s['va'] + i
        td_rva = name_rva - 16
        needle_td = struct.pack('<I', td_rva)
        found_vt = None
        for s2 in cand_secs:
            b2 = data[s2['raw']:s2['raw'] + s2['rsz']]
            pos = 0
            while True:
                j = b2.find(needle_td, pos)
                if j < 0:
                    break
                pos = j + 1
                if j % 4:
                    continue
                # try COL-start variants (Valve/MSVC layout differences)
                for delta in (8, 12, 4, 0):
                    colpos = j - delta
                    if colpos < 0 or colpos % 4:
                        continue
                    col_rva = s2['va'] + colpos
                    col_va = imagebase + col_rva
                    needle_vt = struct.pack('<Q', col_va)
                    for s3 in cand_secs:
                        b3 = data[s3['raw']:s3['raw'] + s3['rsz']]
                        p3 = 0
                        while True:
                            k = b3.find(needle_vt, p3)
                            if k < 0:
                                break
                            p3 = k + 1
                            if k % 8:
                                continue
                            vt_rva = s3['va'] + k + 8
                            slots = []
                            q = k + 8
                            while q + 8 <= len(b3):
                                ptr = struct.unpack_from('<Q', b3, q)[0]
                                if not (0x100000000 <= ptr < 0x200000000 and exec_rva(ptr - imagebase)):
                                    break
                                slots.append(ptr)
                                q += 8
                                if len(slots) >= 512:
                                    break
                            if len(slots) >= 3:
                                found_vt = (vt_rva, slots)
                                break
                        if found_vt:
                            break
                    if found_vt:
                        break
                if found_vt:
                    break
            if found_vt:
                break
        if found_vt:
            vt_rva, slots = found_vt
            if vt_rva in seen:
                continue
            seen.add(vt_rva)
            results.append({'c': cls, 'n': len(slots), 'a': hex(imagebase + vt_rva),
                            'vf': [hex(p) for p in slots]})
    return results

def main():
    out = {'modules': {}, 'note': 'MSVC RTTI scan of installed CS2 build (Source2 stores RTTI in .data/.rdata). Slots = consecutive .text pointers after vtable[-1]=COL. vfunc_N names synthesized from owning class.', 'total_vtables': 0, 'total_slots': 0}
    files = []
    for d in DIRS:
        for fn in sorted(os.listdir(d)):
            if fn.lower() in GAME_MODULES:
                files.append((fn.lower(), os.path.join(d, fn)))
    for name, path in files:
        try:
            vt = dump_module(path)
        except Exception as e:
            print(f'{name}: ERROR {e}', file=sys.stderr)
            continue
        if vt:
            out['modules'][name] = vt
        print(f'{name}: {len(vt)}')
    out['total_vtables'] = sum(len(v) for v in out['modules'].values())
    out['total_slots'] = sum(t['n'] for v in out['modules'].values() for t in v)
    dst = r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\site\public\data\interfaces\vtables.json'
    with open(dst, 'w', encoding='utf-8') as f:
        json.dump(out, f, separators=(',', ':'))
    print(f'\nTOTAL: {out["total_vtables"]} vtables, {out["total_slots"]} slots, {len(out["modules"])} modules')

main()
