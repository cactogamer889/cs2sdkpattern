"""Scan client.dll for LEA instructions referencing key string addresses.
For each target string, find all code references (LEA [rip+disp32]) and report the containing function."""

import idautils
import idc
import idaapi
import ida_bytes

# String addresses found via find_regex
TARGETS = {
    "nametag_legacy": 0x181bb7078,
    "AnimGraphEditorUtils001": 0x1804d9e40,
    "CGlobalLightBase_UpdateState": 0x181c4b2e8,
    "CDecalGameSystem_UpdateDecals": 0x181afd0d8,
    "cl_in_forcebuttonstate": 0x181c32538,
    "weapon_skin_force_legacy": 0x181bcecf8,
    "CCSClientGameStats": 0x181c938f8,
    "C_CsmFovOverride": 0x181c87008,
    "ParticleManager": 0x181b0be80,
    "VOTE_FAILED_GENERIC": 0x181aeece0,
    "flashed_amount": 0x181c0b280,
    "m_flSpread": 0x181bccd50,
    "DecalGameSystemManifest_client": 0x181afd088,
    "SmokeVolumeSystem": 0x181bb1698,
    "weapon_accuracy_nospread": 0x181bce590,
    "UpdateDecals": 0x181afd0c8,
    "CDecalGameSystem_LoopInit": 0x181afd068,
    "AddDecalAndAssignToSlot": 0x181afd0f8,
    "CDecalGameSystem_AddDecal": 0x181afd110,
    "m_flFlashedAmount": 0x181c099e8,
    "ForceButtonsDown_str": 0x181c32550,
    "weapon_skins": 0x181bcec78,
    "cl_batch_entity_list_ops": 0x181c3fca8,
    "DirtySpatialPartitionEntityList": 0x181c60100,
    "m_nFlashedAmountNodeIdx": 0x181b9ad28,
    "cl_smoke_volume_growth": 0x181bc63c8,
}

results = {}
text_start = 0x180001000
text_end = 0x180576000

for name, target_addr in TARGETS.items():
    results[name] = []
    ea = text_start
    while ea < text_end:
        # Get instruction
        insn_size = idc.get_item_size(ea)
        if insn_size == 0:
            ea += 1
            continue
        
        # Check if it's a LEA instruction with RIP-relative addressing
        mnemonic = idc.print_insn_mnem(ea)
        if mnemonic == 'lea':
            # Get the operand - check if it's [rip+disp32]
            op = idc.print_operand(ea, 1)
            if 'rip' in op:
                # Calculate the target address of this LEA's reference
                # LEA reg, [rip+disp32] - the RIP is after this instruction
                next_ea = ea + insn_size
                # Read the disp32
                disp_offset = ea + (insn_size - 4)  # disp32 is last 4 bytes
                disp32 = ida_bytes.get_dword(disp_offset)
                # Sign extend
                if disp32 >= 0x80000000:
                    disp32 = disp32 - 0x100000000
                ref_addr = next_ea + disp32
                
                if ref_addr == target_addr:
                    func_start = idc.get_func_attr(ea, idc.FUNCATTR_START)
                    if func_start == idc.BADADDR:
                        func_start = ea
                    func_name = idc.get_func_name(func_start) or f"sub_{func_start:X}"
                    results[name].append({
                        "func_addr": hex(func_start),
                        "lea_addr": hex(ea),
                        "func_name": func_name
                    })
        ea += insn_size if insn_size > 0 else 1

import json
print(json.dumps(results, indent=2))
