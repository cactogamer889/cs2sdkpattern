"""
IDA Python script: test all patterns for a given module and find new ones.
Run via: mcp__ida-pro__py_exec_file
"""
import ida_bytes
import ida_segment
import idautils
import re
import json

def get_text_segment():
    """Get .text segment bounds"""
    for seg_ea in idautils.Segments():
        seg = ida_segment.getnseg(ida_segment.get_segm_qty() - 1)
        for i in range(ida_segment.get_segm_qty()):
            s = ida_segment.getnseg(i)
            name = ida_segment.get_segm_name(s)
            if name and '.text' in str(name):
                return ida_segment.get_segm_start(s), ida_segment.get_segm_end(s)
    # Fallback: use first segment
    if ida_segment.get_segm_qty() > 0:
        s = ida_segment.getnseg(0)
        return ida_segment.get_segm_start(s), ida_segment.get_segm_end(s)
    return 0, 0

def test_pattern(needle_hex, start, end):
    """Test a pattern using ida_bytes.bin_search"""
    try:
        needle_bytes = bytes.fromhex(needle_hex.replace(' ', '').replace('?', '00'))
        mask = bytearray()
        raw = bytes.fromhex(needle_hex.replace(' ', ''))
        for i in range(0, len(raw), 2):
            if raw[i:i+2] == b'??':
                mask.append(0)
            else:
                mask.append(0xFF)
        
        results = []
        ea = start
        while ea < end:
            found = ida_bytes.bin_search(ea, end, needle_bytes, bytes(mask), ida_bytes.BIN_SEARCH_FORWARD)
            if found != idaapi.BADADDR:
                results.append(found)
                ea = found + 1
                if len(results) >= 10:
                    break
            else:
                break
        return results
    except:
        return []

# Get module bounds
start, end = get_text_segment()
print(f"Module: text segment {hex(start)} - {hex(end)} ({end-start} bytes)")

# Patterns to test (sample from database)
test_patterns = {
    "CreateMove": "48 89 5C 24 18 55 57 41 56 48 8D 6C 24 ?? 48 81 EC B0 00 00 00 8B 01 48 8B F9 81 4A 10 00 02 00 00 45 0F B6 F0 8B 4A 10",
    "DrawCrosshair": "48 8B C4 4C 89 40 18 48 89 50 10 48 89 48 08 55 53 56 57 41 56 48 8D A8 ?? ?? FF FF 48 81 EC F0 08 00 00 4C 89 60 D0 48 8D 35 ?? B6 06 01",
    "DrawLegs": "4C 8B DC 55 53 56 57 41 57 49 8D AB ?? ?? FF FF 48 81 EC ?? ?? 00 00 8B 42 24 4D 8B F9 F2 0F 10 42 1C 49 8B F8 89 44 24",
    "FrameStageNotify": "48 89 5C 24 08 48 89 74 24 18 55 57 41 56 48 8B EC 48 83 EC 50 45 8B F1 48 8B FA 48 8B F1 45 85 C0 0F 85 ?? 05 00 00 E8",
    "GetCommandContext": "40 55 41 56 48 83 EC 68 4C 8B F2 83 F9 06 0F 87 16 03 00 00 48 63 C1 48 8D 15 ?? AA 6E FF 8B 8C 82 84 58 91 00 48 03 CA",
    "RenderDecals": "40 53 55 56 41 56 41 57 48 83 EC 60 48 8D 05 ?? ?? ?? ?? 48 C7 44 24 28 83 04 00 00 48 89 44 24 20 4C 8D 44 24 40 0F 10",
    "RenderSmoke": "48 89 54 24 10 55 57 41 54 48 8D AC 24 40 F9 FF FF 48 81 EC C0 07 00 00 48 8B 05 ?? ?? ?? ?? 4C 8B E2 48 8B BD 08 07 00 00 80 78 58 00 74 1D 48 8D 8F F0 01 00 00",
    "setup_fog": "48 89 5C 24 08 48 89 7C 24 10 55 48 8D AC 24 ?? ?? FF FF 48 81 EC ?? ?? 00 00 33 FF 0F 57 C0 BA ?? ?? ?? ?? 48 89 3D",
    "level_shutdown": "40 53 48 83 EC 30 80 B9 0E 13 00 00 00 48 8B D9 0F 84 ?? ?? ?? ?? 48 8B 05 ?? ?? ?? ?? F3 0F 10",
    "PhysicsRunThink_Controller": "48 89 5C 24 20 57 48 81 EC D0 06 00 00 48 8B 01 48 8B F9 FF 90 E0 06 00 00",
}

print("\n=== PATTERN TEST RESULTS ===")
for name, needle in test_patterns.items():
    results = test_pattern(needle, start, end)
    status = "OK" if len(results) == 1 else f"MATCHES={len(results)}"
    addrs = ', '.join(hex(r) for r in results[:3])
    print(f"  {name}: {status} {addrs}")
