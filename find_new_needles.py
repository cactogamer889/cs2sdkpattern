"""
IDA Python script: For each function name, search for a related string,
follow xrefs to find the code, extract bytes from the function body
as a potential needle, and test uniqueness.
"""
import idautils
import ida_bytes
import ida_name
import ida_funcs
import ida_search
import ida_idaapi

def find_string_xrefs(search_str):
    """Find all string addresses containing search_str, return code xrefs."""
    results = []
    for s in idautils.Strings():
        sval = str(s)
        if search_str.lower() in sval.lower():
            ea = s.ea
            for xref in idautils.XrefsTo(ea, 0):
                func = ida_funcs.get_func(xref.frm)
                if func:
                    results.append({
                        'string': sval,
                        'str_ea': ea,
                        'xref_ea': xref.frm,
                        'func_ea': func.start_ea,
                    })
    return results

def extract_needle(func_ea, start_offset=0, length=30):
    """Extract bytes from a function as a potential needle, with ? wildcards for relocs."""
    needle_parts = []
    for i in range(start_offset, start_offset + length):
        ea = func_ea + i
        b = ida_bytes.get_byte(ea)
        if b is None:
            break
        # Check if this is a RIP-relative addressing instruction
        # by looking at surrounding context
        needle_parts.append(f'{b:02X}')
    return ' '.join(needle_parts)

def extract_riprel_needle(func_ea, length=30):
    """Extract bytes replacing RIP-relative offsets with wildcards."""
    import ida_bytes as ib
    import ida_segment

    # Get module base
    seg = ida_segment.get_first_seg()
    base = seg.start_ea if seg else 0

    needle_parts = []
    for i in range(length):
        ea = func_ea + i
        b = ib.get_byte(ea)
        if b is None:
            break
        # RIP-relative mod/rm detection for mov/add/lea/etc
        # Check if this byte + next could be RIP-relative
        # Simplified: just wildcard bytes that look like offsets
        if i >= 2:
            prev1 = ib.get_byte(ea - 1) or 0
            prev2 = ib.get_byte(ea - 2) or 0
            # REX.W + 8B/8D/03/89/8D + mod=00 rm=101 => RIP-relative
            if prev1 in (0x8B, 0x8D, 0x03, 0x89, 0x05, 0x0D, 0x15, 0x1D, 0x25, 0x2D, 0x35, 0x3D):
                modrm = prev1
                if (modrm & 0xC7) == 0x05:  # mod=00, rm=101 = RIP-relative
                    # Skip next 4 bytes (the displacement)
                    remaining = length - (i + 4)
                    if remaining > 0:
                        needle_parts.append('??')
                        # Skip the 4-byte displacement
                        for j in range(4):
                            i += 1
                            needle_parts.append('??')
                        continue
        needle_parts.append(f'{b:02X}')
    return ' '.join(needle_parts)


# Function identification map: name -> strings to search for
FUNC_MAP = {
    "CClient_SendMovePacket": ["SendMovePacket", "SendMove", "CLC_Move"],
    "Engine_NetworkGameClient_SetSignonState": ["SetSignonState", "CNETMsg_SignonState", "NET_SignonState"],
    "CServerSideClient_ProcessServerInfo": ["ProcessServerInfo", "svc_ServerInfo", "CNETMsg_ServerInfo"],
    "Engine_GetLevelNameShort": ["levelname_short", "GetLevelNameShort", "m_strLevelNameShort"],
    "Engine_LoadGameInfo": ["LoadGameInfo", "gameinfo", "CGameInfo"],
    "Engine_NetTimeoutDisconnect": ["NetTimeout", "timed out", "CL_NetTimeout"],
    "GetScreenAspectRatio": ["GetScreenAspectRatio", "aspect_ratio", "pixelAspectRatio"],
    "engine_client_cmd": ["ClientCmd", "Cbuf_AddText", "EngineClientCmd"],
    "GeneratePrimitives": ["GeneratePrimitives", "CSceneAnimatableObject"],
    "CAnimatableSceneObjectDescRender": ["AnimatableSceneObject", "SceneObjectDesc"],
    "CSceneSystem_InitGfxObjects": ["InitGfxObjects", "CSceneSystem_Init"],
    "CSceneSystem_RenderViewLayer_Dispatch": ["RenderViewLayer", "RenderSceneDrawList"],
    "DrawAggeregateObject": ["DrawAggregate", "DrawAggeregate"],
    "DrawObject_legacy": ["DrawObject_legacy", "LegacyDraw"],
    "SceneSystem_Thread_RenderSceneDrawList": ["RenderSceneDrawList", "SceneDrawList"],
    "ToneMapUpdate": ["ToneMap", "CTonemapController", "tonemap_controller"],
    "UpdateLightObject": ["UpdateLight", "CLightComponent", "light_update"],
    "pSceneSystem": ["SceneSystem_002", "CSceneSystem"],
    "draw_scene_object_array": ["DrawSceneObjectArray", "scene_object_array"],
    "draw_skybox_array": ["DrawSkyboxArray", "skybox_array", "gpucullskybox"],
    "sort_primitives": ["SortPrimitives", "sort_primitives"],
    "hooks_488BC453": ["48 8B C4 53 57 41 54"],
}

print("=== Searching for functions by string xrefs ===\n")
for func_name, search_strings in FUNC_MAP.items():
    print(f"\n--- {func_name} ---")
    found = False
    for s in search_strings:
        hits = find_string_xrefs(s)
        if hits:
            for h in hits[:3]:
                prologue = extract_needle(h['func_ea'], 0, 40)
                print(f"  string '{h['string']}' @ {hex(h['str_ea'])} -> func @ {hex(h['func_ea'])}")
                print(f"  prologue: {prologue}")
                found = True
    if not found:
        print("  NO STRING XREFS FOUND")
