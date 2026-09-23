import sys, struct

PATH = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll"
data = open(PATH, 'rb').read()

e_lfanew = struct.unpack_from('<I', data, 0x3C)[0]
nsec = struct.unpack_from('<H', data, e_lfanew + 6)[0]
optsz = struct.unpack_from('<H', data, e_lfanew + 20)[0]
opt_off = e_lfanew + 24
magic = struct.unpack_from('<H', data, opt_off)[0]
imagebase = struct.unpack_from('<Q', data, opt_off + 24)[0]
sect_off = opt_off + optsz
secs = []
for i in range(nsec):
    o = sect_off + i * 40
    name = data[o:o+8].rstrip(b'\0').decode('latin1')
    vsize, va, rsize, raw = struct.unpack_from('<IIII', data, o + 8)
    chars = struct.unpack_from('<I', data, o + 36)[0]
    secs.append(dict(name=name, vsize=vsize, va=va, rsize=rsize, raw=raw, chars=chars))

print("imagebase=0x%X magic=0x%X" % (imagebase, magic))
for s in secs:
    print("sec %-8s va=0x%08X vsize=0x%X raw=0x%X exec=%d" % (
        s['name'], s['va'], s['vsize'], s['raw'], bool(s['chars'] & 0x20000000)))

hints = [
    "AnimGraphRebuild", "AnimGraph", "BuildTemplateMaterialFromFile", "nametag", "TemplateMaterial",
    "BuildTemplate", "GetCSWeaponData", "m_flSpread", "CSWeaponBaseGun", "GetLocalController",
    "localPlayerController", "GetPlayerMoney", "m_iAccount", "GetSettingString", "SettingString",
    "TournamentTeamName", "GetTournamentTeam", "TournamentTeamFlag", "CGlobalLightBase::UpdateState",
    "IsFakePlayer", "m_bIsFakePlayer", "CheckJumpButton", "m_flWaterJumpTime", "VOTE_FAILED",
    "OnVoteResult", "VoteResult", "InvalidatePhysics", "BatchedInvalidate", "QueuePostDataUpdates",
    "PostDataUpdate", "regenerate_weapon_skins", "cl_firstperson_legs", "SetDynamicAttributeValue",
    "DynamicAttribute", "CEntitySpawner", "PerTickOrchestrator", "cs_observer_observerservices",
    "SpectatorClientCmd", "thirdperson_default", "CAM_Think", "ThinkReturn", "TraceShape",
    "FindHudElement", "m_hHudElements", "TraceBullet", "fov_sensitivity", "update_fov", "round_end",
    "TraceShapeServer", "GetTournamentTeamNameById", "GetTournamentTeamFlagById",
]
print("\n--- hint string hits ---")
for h in hints:
    b = h.encode()
    offs = []
    st = 0
    while True:
        i = data.find(b, st)
        if i < 0:
            break
        offs.append(i)
        st = i + 1
        if len(offs) > 20:
            break
    print("%-40s %d  %s" % (h, len(offs), ['0x%X' % o for o in offs[:6]]))
