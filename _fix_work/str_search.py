import sys
sys.path.insert(0, r'D:\projetos\abandonados\cheats\CHEATS\RAGE\cs2-universal-offsets\_fix_work')
from pe_lib import *

img, imagebase, sects, dd_rva, dd_size = load_pe()

names = ["GetPlayerKills", "GetPlayerDeaths", "GetPlayerAssists", "GetPlayerMVPs",
         "GetPlayerPing", "GetPlayerRoundKills", "IsPlayerConnected", "IsPlayerAlive",
         "GetMatchmakingStatusString", "UpdateSessionSettings", "ValidateDirectChallengeCode",
         "get_inaccuracy", "get_inaccuracy(", "Inaccuracy", "MatchmakingStatus",
         "Source2ClientPrediction001", "IPrediction"]
for nm in names:
    b = nm.encode()
    pos = []
    start = 0
    while True:
        i = img.find(b, start)
        if i < 0: break
        pos.append(i)
        start = i + 1
    ctx = []
    for p in pos[:6]:
        s = cstr(img, max(0, p - 8), 200)
        ctx.append(f'0x{p:x}')
    print(f'{nm!r}: {len(pos)} hits {ctx}')
    for p in pos[:4]:
        # show surrounding printable context
        lo = max(0, p - 40); hi = min(len(img), p + len(b) + 60)
        raw = bytes(c if 32 <= c < 127 else 46 for c in img[lo:hi])
        print(f'    @{p:#x}: {raw.decode()}')
