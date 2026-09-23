import struct

PATH = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll"
data = open(PATH, 'rb').read()

def ctx(off, before=40, after=90):
    s = max(0, off - before)
    chunk = data[s:off + after]
    txt = ''.join(chr(c) if 32 <= c < 127 else '.' for c in chunk)
    return txt

def findall(b, limit=40):
    res, st = [], 0
    while len(res) < limit:
        i = data.find(b, st)
        if i < 0: break
        res.append(i); st = i + 1
    return res

# contexts for key strings
groups = {
    "AnimGraph": 21, "nametag": 13, "GetTournamentTeam": 7, "VOTE_FAILED": 21,
    "CEntitySpawner": 21, "DynamicAttribute": 3, "InvalidatePhysics": 6, "TraceShape": 8,
    "round_end": 8, "m_iAccount": 5, "GetCSWeaponData": 2, "m_flSpread": 2,
    "GetPlayerMoney": 2, "GetSettingString": 2, "IsFakePlayer": 2, "m_flWaterJumpTime": 2,
    "cs_observer_observerservices": 2, "thirdperson_default": 2, "regenerate_weapon_skins": 2,
    "cl_firstperson_legs": 3, "QueuePostDataUpdates": 2, "CGlobalLightBase::UpdateState": 2,
    "SpectatorClientCmd": 3, "PostDataUpdate": 6, "CSWeaponBaseGun": 7, "SettingString": 3,
    "nametag_material": 3,
}
for s, lim in groups.items():
    offs = findall(s.encode(), lim)
    print("=== %s (%d-shown) ===" % (s, len(offs)))
    for o in offs:
        print("  0x%X: %s" % (o, ctx(o)))
    print()

print("=== alternate searches ===")
alts = ["Rebuild", "HudElement", "hud_element", "TraceBullet", "trace_bullet", "fov_sens",
        "sensitivity", "CAM_Think", "cam_think", "ThinkReturn", "PerTick", "SetDynamicAttr",
        "DynamicAttribute", "GetTournamentTeamNameById", "Observe", "WaterJump", "CheckJump",
        "vote_failed", "VoteFailed", "OnVote", "ResultString", "fov", "template_material",
        "nametag", "FirstpersonLegs", "firstperson_legs", "spawner", "Orchestrator"]
for s in alts:
    offs = findall(s.encode(), 15)
    print("%-28s %d %s" % (s, len(offs), ['0x%X' % o for o in offs[:8]]))
