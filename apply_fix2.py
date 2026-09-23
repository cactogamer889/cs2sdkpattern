import re

# (name, new_module_or_None, needle)
fixes = [
    # engine2 fixes from 25858b16 (verified n=1 on engine2)
    ("SetSettingString", None, "48 89 5C 24 08 48 89 74 24 10 57 48 81 EC 50 01 00 00 48 8B DA 49 8B F8 48 8B CB 48 8D 15"),
    ("GetScreenAspectRatio", None, "48 8B C4 48 81 EC B8 00 00 00 33 C9 48 8D 15 2D B5 53 00 89 4C 24 30 0F 57 C0 66 89 4C 24 34"),
    ("engine_client_cmd", None, "48 8B C4 48 89 58 08 48 89 68 10 48 89 70 18 57 41 56 41 57 48 81 EC D0 00 00 00 0F 29 70 D8"),
    ("SendMovePacket", None, "40 55 53 41 56 48 8D 6C 24 F0 48 81 EC 10 01 00 00 4C 8B F1 C7 44 24 20 FF FF FF FF 33 C0"),
    # module corrections: needles verified in client.dll, DB says engine2
    ("IsPartyMember", "client.dll", None),
    ("GetHostSteamId", "client.dll", None),
    ("GetConfirmedMatchPlayerCount", "client.dll", None),
    # server
    ("CheckJumpButtonWater", None, "48 89 5C 24 10 48 89 74 24 18 57 48 83 EC 40 0F 29 74 24 30 48 8B FA 48 8B D9 E8 B1 EA D2 FF 48 8D 35"),
    # scenesystem
    ("GeneratePrimitives", None, "48 8B C4 4C 89 48 20 4C 89 40 18 48 89 50 10 48 89 48 08 55 53 48 8D 68 E8 48 81 EC 08 01 00 00"),
    ("SceneSystem_Thread_RenderSceneDrawList", None, "48 89 5C 24 10 4C 89 44 24 18 48 89 4C 24 08 55 56 57 41 54 41 55 41 56 41 57 48 8D 6C 24 E0 48 81 EC 20 01 00 00"),
    ("DrawObject_legacy", None, "48 8B C4 4C 89 48 20 4C 89 40 18 88 50 10 48 89 48 08 55 48 8D A8 18 F9 FF FF 48 81 EC E0 07 00 00"),
    ("hooks_488BC453", None, "48 8B C4 4C 89 48 20 4C 89 40 18 88 50 10 48 89 48 08 55 48 8D A8 18 F9 FF FF 48 81 EC E0 07 00 00"),
]

with open('src/patterns/database.rs', encoding='utf-8') as f:
    db = f.read()

count = 0
for item in fixes:
    name, module, needle = item
    if module:
        # change module field for this pattern name
        pat = re.compile(r'(name:\s*"' + re.escape(name) + r'"[^\n]*?module:\s*")([^"]+)(")')
        if pat.search(db):
            db = pat.sub(lambda m: m.group(1) + module + m.group(3), db, count=1)
            count += 1
            print(f"  MODULE -> {module}: {name}")
        else:
            # multi-line format
            pat2 = re.compile(r'(name:\s*"' + re.escape(name) + r'",\s*\n\s*module:\s*")([^"]+)(")')
            if pat2.search(db):
                db = pat2.sub(lambda m: m.group(1) + module + m.group(3), db, count=1)
                count += 1
                print(f"  MODULE -> {module}: {name} (multiline)")
            else:
                print(f"  MODULE NOT FOUND: {name}")
    if needle:
        pat = re.compile(r'(name:\s*"' + re.escape(name) + r'"[^\n]*?needle:\s*")([^"]+)(")')
        if pat.search(db):
            db = pat.sub(lambda m: m.group(1) + needle + m.group(3), db, count=1)
            count += 1
            print(f"  NEEDLE: {name}")
        else:
            pat2 = re.compile(r'(name:\s*"' + re.escape(name) + r'",\s*\n\s*(?:module:\s*"[^"]+",\s*\n\s*)?needle:\s*")([^"]+)(")')
            if pat2.search(db):
                db = pat2.sub(lambda m: m.group(1) + needle + m.group(3), db, count=1)
                count += 1
                print(f"  NEEDLE: {name} (multiline)")
            else:
                print(f"  NEEDLE NOT FOUND: {name}")

with open('src/patterns/database.rs', 'w', encoding='utf-8') as f:
    f.write(db)

print(f"\nApplied {count} changes")
