import json, sys, time
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *

t0 = time.time()
img, imagebase, sects, dd_rva, dd_size = load_pe()
text_s = sect(sects, '.text')
text_rva, text_vsize = text_s['va'], text_s['vsize']
text = img[text_rva:text_rva + text_vsize]
pdata = Pdata(img, dd_rva, dd_size)
print(f'imagebase=0x{imagebase:x} sizeof_img=0x{len(img):x} text=[0x{text_rva:x},0x{text_rva+text_vsize:x}) size={text_vsize/1e6:.1f}MB pdata_funcs={len(pdata.ents)} load={time.time()-t0:.1f}s')
print('sections:', [(s['name'], hex(s['va']), hex(s['vsize'])) for s in sects])

needles = {
 "Update": "48 8B C4 89 50 ? 48 89 48 ? 55 53 56 57",
 "ValidateDirectChallengeCode": "4C 8B DC 48 83 EC 68 48 8D 05 ?? ?? ?? ?? 45 33 C9 49 89 43 E8",
 "get_inaccuracy": "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D ?? ?? ?? ?? 89 44 24 30 0F 57 C0 66 89 44 24 35 0F 57 C9 0F 11 44 24 37 BA FF FF FF FF 45 33 C0",
 "UpdateSessionSettings": "48 89 5C 24 08 55 48 8B EC 48 83 EC 40 48 8D 05 ?? ?? ?? ?? 33 DB 48 89 45 F0 4C 8D 05 ?? ?? ?? ??",
 "GetMatchmakingStatusString": "40 53 48 83 EC ? 8B 15 ? ? ? ? 48 8B D9 65 48 8B 04 25 ? ? ? ? B9",
}
gp_needle = "48 89 5C 24 ? 48 89 74 24 ? 57 48 83 EC ? 48 8B CA FF 15 ? ? ? ? 48 8B 1D"
for n in ["IsPlayerConnected","IsPlayerAlive","GetPlayerPing","GetPlayerKills","GetPlayerRoundKills","GetPlayerAssists","GetPlayerDeaths","GetPlayerMVPs"]:
    needles[n] = gp_needle

recorded = {  # from patterns.json
 "Update": 10743056,
 "ValidateDirectChallengeCode": 319328,
 "get_inaccuracy": 323072,
 "UpdateSessionSettings": 16561136,
 "GetMatchmakingStatusString": 1387712,
 "IsPlayerConnected": 16308688, "IsPlayerAlive": 16308688, "GetPlayerPing": 16308688,
 "GetPlayerKills": 16308688, "GetPlayerRoundKills": 16308688, "GetPlayerAssists": 16308688,
 "GetPlayerDeaths": 16308688, "GetPlayerMVPs": 16308688,
}

report = {}
for name, p in needles.items():
    t = time.time()
    hits = scan_text(text, text_rva, p)
    first = hits[0] if hits else None
    rec = recorded[name]
    report[name] = dict(n=len(hits), first=first, recorded=rec,
                        first_matches_recorded=(first == rec), hits_head=hits[:6])
    print(f'{name:32s} n={len(hits):6d} first=0x{first:x} recorded=0x{rec:x} match={first==rec} ({time.time()-t:.1f}s)')
    if len(hits) <= 40:
        print('   hits:', [hex(h) for h in hits])

json.dump(report, open(r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work\inventory.json', 'w'), indent=1)
print('done', time.time() - t0)
