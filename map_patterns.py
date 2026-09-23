"""
Map patterns from user's file to database.rs entries.
The user's file uses names like CREATEMOVE_PATTERN, our database uses names like CreateMove.
"""
import re

# User's patterns that subagents confirmed work
user_patterns = {
    "CREATEMOVE_PATTERN": "48 8B C4 4C 89 40 ? 48 89 48 ? 55 53 57",
    "OVERRIDEVIEW_PATTERN": "40 53 57 48 83 EC ? 48 8B FA E8",
    "DRAWSCOPEOVERLAY_PATTERN": "48 8B C4 53 57 48 83 EC ? 48 8B FA",
    "DRAWLEGS_PATTERN": "4C 8B DC 55 53 56 57 41 57",
    "VALIDATEINPUT_PATTERN": "40 53 48 83 EC ? 48 8B D9 E8 ? ? ? ? 33 C0 C6 83 ? ? ? ? 00 48 C7 83",
    "DRAWCROSSHAIR_PATTERN": "48 89 5C 24 ? 57 48 83 EC ? 48 8B D9 E8 ? ? ? ? 48 85 C0",
    "TRACESHAPE_PATTERN": "48 89 54 24 ? 48 89 4C 24 ? 55 53 56 57 41 54 41 56 41 57 48 8D AC 24 ? ? ? ? B8",
    "FRAMESTAGENOTIFY_PATTERN": "48 89 5C 24 ? 48 89 6C 24 ? 57 48 83 EC ? 48 8B F9 33 ED",
    "ONADDENTITY_PATTERN": "48 89 74 24 ? 57 48 83 EC ? 41 B9 ? ? ? ? 41 8B C0 41 23 C1 48 8B F2 41 83 F8 ? 48 8B F9 44 0F 45 C8 41 81 F9 ? ? ? ? 73 ? FF 81",
    "ONREMOVEENTITY_PATTERN": "48 89 74 24 ? 57 48 83 EC ? 41 B9 ? ? ? ? 41 8B C0 41 23 C1 48 8B F2 41 83 F8 ? 48 8B F9 44 0F 45 C8 41 81 F9 ? ? ? ? 73 ? FF 89",
    "RENDERDECALS_PATTERN": "44 88 4C 24 ? 55 53 41 54",
    "GETVIEWANGLES_PATTERN": "4C 8B C1 85 D2 74 ? 48 8D 05",
    "SETVIEWANGLES_PATTERN": "85 D2 75 ? 48 63 81",
    "LEVELINIT_PATTERN": "48 89 74 24 ? 57 48 83 EC ? 48 8B 0D ? ? ? ? 48 8B FA",
    "LEVELSHUTDOWN_PATTERN": "48 83 EC ? 48 8B 0D ? ? ? ? 48 8D 15 ? ? ? ? 45 33 C9 45 33 C0 ? ? ? FF 50 ? 48 85 C0 74 ? 48 8B 0D ? ? ? ? 48 8B D0 ? ? ? 41 FF 50 ? 48 83 C4",
    "FLASHOVERLAY_PATTERN": "85 D2 0F 88 ? ? ? ? 48 89 4C 24 ? 55 56",
    "FORCEBUTTONSDOWN_PATTERN": "48 89 5C 24 ? 48 89 6C 24 ? 57 48 81 EC ? ? ? ? 48 83 79 ? 00",
    "CALCVIEWMODEL_PATTERN": "40 55 53 56 41 56 41 57 48 8B EC",
    "GETPARTICLEMANAGER_PATTERN": "48 8B 05 ? ? ? ? C3 ? ? ? ? ? ? ? ? 48 89 5C 24 ? 57 B8",
    "GETENTITYBYINDEX_PATTERN": "4C 8D 49 ? 81 FA",
    "FINDHUDELEMENT_PATTERN": "40 53 48 83 EC ? 48 8B 05 ? ? ? ? 48 8B D9 48 85 C0 74 ? 48 89 5C 24",
    "SHOULDSHOWHUDELEMENTS_PATTERN": "48 83 EC ? 48 8B 0D ? ? ? ? 48 85 C9 74 ? E8 ? ? ? ? 84 C0 74",
    "DRAWOVERHEAD_PATTERN": "40 53 48 83 EC ? 48 8B D9 83 FA ? 75",
    "REGENERATEWEAPONSKINS_PATTERN": "48 83 EC ? E8 ? ? ? ? 48 85 C0 0F 84 ? ? ? ? 48 8B 10",
    "SHUTDOWN_PATTERN": "48 8B C4 48 81 EC ? ? ? ? 8B 0D",
    "GETMAPBSPNAME_PATTERN": "48 8B 0D ? ? ? ? ? ? ? 48 FF A0 ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? ? 48 89 5C 24 ? 57 48 83 EC ? 41 8B D8",
    "GETLEVELNAME_PATTERN": "48 83 EC ? E8 ? ? ? ? 84 C0 74 ? 48 8D 05 ? ? ? ? 48 83 C4 ? C3 48 8B 0D ? ? ? ? 48 85 C9 74 ? 83 B9 ? ? ? ? ? 7C ? 48 8B 89 ? ? ? ? 48 8D 05 ? ? ? ? 48 85 C9 48 0F 45 C1 48 83 C4 ? C3 48 8D 05 ? ? ? ? 48 83 C4 ? C3 ? ? ? ? ? ? ? ? ? ? ? ? 48 83 EC",
    "ISCONNECTED_PATTERN": "48 8B 05 ? ? ? ? 48 85 C0 74 ? 83 B8 ? ? ? ? ? 0F 9D C0",
    "RUNCOMMAND_PATTERN": "48 8B C4 48 89 58 ? 48 89 68 ? 48 89 70 ? 57 41 56 41 57 48 81 EC ? ? ? ? 0F 29 70 ? 41 0F B6 E9",
    "GETASPECTRATIO_PATTERN": "48 83 EC ? 48 8D 0D ? ? ? ? E8 ? ? ? ? 0F 57 C9",
    "CONNECT_PATTERN": "48 89 5C 24 ? 48 89 6C 24 ? 48 89 74 24 ? 57 48 83 EC ? 44 89 81",
    "CANIMATABLESCENEOBJECTDESCRENDER_PATTERN": "48 8B C4 48 89 50 ? 48 89 48 ? 53 56",
    "DRAWAGGREGATESCENEOBJECT_PATTERN": "48 8B C4 4C 89 40 ? 48 89 50 ? 55 53 41 57",
    "THREAD_RENDERSCENEDRAWLIST_PATTERN": "48 89 5C 24 10 4C 89 44 24 18 48 89 4C 24 08 55 56 57 41 54 41 55 41 56 41 57 48 8D",
}

# Mapping to database names
mapping = {
    "CREATEMOVE_PATTERN": "CreateMove",
    "OVERRIDEVIEW_PATTERN": "OverrideView",
    "DRAWSCOPEOVERLAY_PATTERN": "DrawScopeOverlay",
    "DRAWLEGS_PATTERN": "DrawLegs",
    "VALIDATEINPUT_PATTERN": "ValidateInput",
    "DRAWCROSSHAIR_PATTERN": "DrawCrosshair",
    "TRACESHAPE_PATTERN": "TraceShape",
    "FRAMESTAGENOTIFY_PATTERN": "FrameStageNotify",
    "ONADDENTITY_PATTERN": "OnAddEntity",
    "ONREMOVEENTITY_PATTERN": "OnRemoveEntity",
    "RENDERDECALS_PATTERN": "RenderDecals",
    "GETVIEWANGLES_PATTERN": "GetViewAngles",
    "SETVIEWANGLES_PATTERN": "SetViewAngles",
    "LEVELINIT_PATTERN": "LevelInit",
    "LEVELSHUTDOWN_PATTERN": "LevelShutdown",
    "FLASHOVERLAY_PATTERN": "FlashOverlay",
    "FORCEBUTTONSDOWN_PATTERN": "ForceButtonsDown",
    "CALCVIEWMODEL_PATTERN": "CalcViewmodel",
    "GETPARTICLEMANAGER_PATTERN": "ParticleManagerGetter",
    "GETENTITYBYINDEX_PATTERN": "GetEntityByIndex",
    "FINDHUDELEMENT_PATTERN": "FindHudElement",
    "SHOULDSHOWHUDELEMENTS_PATTERN": "ShouldShowHudElements",
    "DRAWOVERHEAD_PATTERN": "DrawOverHead",
    "REGENERATEWEAPONSKINS_PATTERN": "RegenerateWeaponSkin",
    "SHUTDOWN_PATTERN": "Shutdown",
    "GETMAPBSPNAME_PATTERN": "GetMapBspName",
    "GETLEVELNAME_PATTERN": "Engine_GetLevelName",
    "ISCONNECTED_PATTERN": "Engine_IsConnected",
    "RUNCOMMAND_PATTERN": "RunCommand",
    "GETASPECTRATIO_PATTERN": "GetAspectRatio",
    "CONNECT_PATTERN": "Connect",
    "CANIMATABLESCENEOBJECTDESCRENDER_PATTERN": "CAnimatableSceneObjectDescRender",
    "DRAWAGGREGATESCENEOBJECT_PATTERN": "DrawAggregateSceneObject",
    "THREAD_RENDERSCENEDRAWLIST_PATTERN": "SceneSystem_Thread_RenderSceneDrawList",
}

# Read database
with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

db_names = set(re.findall(r'name:"([^"]+)"', db))

print("=== MAPPING USER PATTERNS TO DATABASE ===\n")
for user_name, db_name in sorted(mapping.items()):
    needle = user_patterns[user_name]
    in_db = db_name in db_names
    print(f"  {user_name} -> {db_name}: {'EXISTS' if in_db else 'MISSING'} | needle={needle[:60]}...")
