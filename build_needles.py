import struct, sys, json
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

PATH = r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\bin\win64\client.dll"
data = open(PATH, 'rb').read()
md = Cs(CS_ARCH_X86, CS_MODE_64)

ITEMS = [
    ("AnimGraphRebuild", 0x1B3770),
    ("BuildTemplateMaterialFromFile", 0x7FF030),
    ("C_CSWeaponBaseGun_GetSpread", 0x80B700),
    ("GetLocalController", 0x968CB0),
    ("GetPlayerMoney", 0xFA8100),
    ("GetSettingString", 0xFB01C0),
    ("GetTournamentTeamNameById", 0xFB4080),
    ("GetTournamentTeamFlagById", 0xFB3F00),
    ("GlobalLightUpdateState", 0xB21930),
    ("IsFakePlayer", 0xFC7EF0),
    ("MovementServices_CheckJumpButton", None),
    ("OnVoteResult", 0xEABB80),
    ("PerformBatchedInvalidatePhysicsRecursive", 0x9CC8E0),
    ("QueuePostDataUpdates", 0x15B55D0),
    ("RegenerateWeaponSkin_v2", 0x9B4B0),
    ("RemoveLegs", 0xE3510),
    ("SetDynamicAttributeValue_raw", None),
    ("Spawner_PerTickOrchestrator", 0x169C30),
    ("SpectatorInput", 0x8528D0),
    ("ThirdPersonReset", 0x8E280),
    ("ThinkReturn", None),
    ("TraceShape", 0xA180F0),
    ("find_hud_element", 0xE74890),
    ("trace_bullet_update", None),
    ("update_fov_sensitivity", 0xCD61D0),
    ("GameSystem_Think_CheckSteamBan", 0xEAB480),
    ("CGameRules_TerminateRound", 0x1064630),
]

PREFIXES = set(range(0x40, 0x50)) | {0x26, 0x2E, 0x36, 0x3E, 0x64, 0x65, 0x66, 0x67, 0xF0, 0xF2, 0xF3}

def primary_opcode(b, s, e):
    i = s
    while i < e and b[i] in PREFIXES:
        i += 1
        if i > s + 3: break
    if i >= e: return None, None
    if b[i] == 0x0F:
        return None, None  # 0F group (jcc handled separately)
    return i, b[i]

def window_and_masks(start, want, imm=True, rel=True, rip=True):
    masked = [False] * want
    # linear disasm to instruction boundaries
    off = start
    insns = []
    while off < start + want:
        got = None
        for ins in md.disasm(data[off:off + 15], off):
            if ins.address != off: continue
            got = ins; break
        if got is None:
            break
        insns.append(got)
        off += got.size
        if got.mnemonic in ('ret', 'int3', 'jmp') and got.size <= 2:
            break
    end = min(start + want, off)
    for ins in insns:
        s, e = ins.address, ins.address + ins.size
        if e > end: e = end
        raw = data[s:ins.address + ins.size]
        mn = ins.mnemonic
        # RIP-relative disp
        if rip and 'rip' in ins.op_str:
            for i in range(len(raw) - 4):
                if (raw[i] & 0xC7) == 0x05:
                    a, b2 = s + i + 1, s + i + 5
                    for k in range(max(a, start), min(b2, end)):
                        masked[k - start] = True
                    break
        # branch/call rel
        if rel and ('0x' in ins.op_str) and ('[' not in ins.op_str):
            if mn.startswith('j') or mn in ('call', 'loop', 'loope', 'loopne', 'jecxz', 'jrcxz'):
                if ins.size == 2:
                    rng = (s + 1, s + 2)
                elif ins.size in (5, 6):
                    rng = (s + ins.size - 4, s + ins.size)
                else:
                    rng = None
                if rng:
                    for k in range(max(rng[0], start), min(rng[1], end)):
                        masked[k - start] = True
        # immediates of 80/81/82/83/C6/C7/68/6A
        if imm:
            pi, op = primary_opcode(raw, 0, len(raw))
            if op is not None:
                base = s + pi
                if op in (0x81, 0xC7, 0x68):
                    n = 4
                elif op in (0x80, 0x82, 0x83, 0xC6, 0x6A):
                    n = 1
                else:
                    n = 0
                if n:
                    a = ins.address + ins.size - n
                    for k in range(max(a, start), min(ins.address + ins.size, end)):
                        masked[k - start] = True
    return end - start, masked

def make_needle(start, want, imm=True, rel=True, rip=True):
    ln, masked = window_and_masks(start, want, imm, rel, rip)
    if ln < 16:
        ln = min(want, 40)
        masked = [False] * ln
    toks = []
    for i in range(ln):
        if masked[i]:
            toks.append('?')
        else:
            toks.append('%02X' % data[start + i])
    return ' '.join(toks)

def count_matches(needle):
    toks = needle.split()
    pat = bytes(0 if t == '?' else int(t, 16) for t in toks)
    wild = [t == '?' for t in toks]
    n = len(pat)
    d = data
    cnt = 0
    first = None
    anchor = next((k for k in range(n) if not wild[k]), None)
    if anchor is None:
        return 0, None
    av = pat[anchor]
    start_scan = 0
    while True:
        j = d.find(bytes([av]), start_scan)
        if j < 0: break
        p = j - anchor
        if p >= 0 and p + n <= len(d):
            ok = True
            for k in range(n):
                if not wild[k] and d[p + k] != pat[k]:
                    ok = False; break
            if ok:
                cnt += 1
                if first is None: first = p
        start_scan = j + 1
    return cnt, first

results = []
attempts_report = []
for name, off in ITEMS:
    if off is None:
        results.append({"name": name, "new_needle": "", "matches": 0, "status": "failed"})
        continue
    best = None
    configs = []
    if name == "RemoveLegs":
        # twin registration fn at 0xE37D0 identical for first 90 bytes -> need long concrete window
        configs = [(96, False, False, False), (128, False, False, False)]
    for want in (40, 48, 32):
        configs.append((want, True, True, True))
    for want in (40, 48):
        configs.append((want, False, True, True))
    configs.append((40, True, False, True))
    configs.append((40, True, True, False))
    configs.append((48, False, False, False))
    configs.append((40, False, False, False))
    configs.append((48, True, False, False))
    for cfg in configs:
        nd = make_needle(off, *cfg)
        cnt, first = count_matches(nd)
        tag = "L%d imm=%s rel=%s rip=%s" % cfg
        print("#DBG %s %s -> n=%s first=%s" % (name, tag, cnt, hex(first) if first is not None else None), file=sys.stderr)
        if cnt == 1 and first == off:
            best = (nd, cnt, tag)
            break
        if cnt == 1 and first != off:
            attempts_report.append("%s: n=1 but at 0x%X (cfg %s)" % (name, first, tag))
        if best is None or abs(cnt - 1) < abs(best[1] - 1):
            best = (nd, cnt, tag)
        if cnt == 0:
            continue
    nd, cnt, tag = best
    # re-count final
    cnt2, first2 = count_matches(nd)
    status = "ok" if cnt2 == 1 and first2 == off else ("failed" if cnt2 == 0 else "n=%d" % cnt2)
    results.append({"name": name, "new_needle": nd, "matches": cnt2, "status": status})
    attempts_report.append("%s: fn@0x%X cfg[%s] n=%d first=0x%X" % (name, off, tag, cnt2, first2 if first2 is not None else -1))

print(json.dumps(results, indent=1))
print("\n-- details --")
for a in attempts_report:
    print(a)
