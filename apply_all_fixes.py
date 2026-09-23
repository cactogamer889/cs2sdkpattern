"""
Batch update all confirmed working patterns from subagent results.
Run this to apply all fixes at once.
"""

# Patterns confirmed working from all subagents combined
updates = {
    # client.dll patterns
    "ProcessInput": {
        "old_needle_partial": "ProcessInput",
        "new_needle": "85 D2 0F 85 ?? ?? ?? ?? 48 8B C4 55 53 41 57 48 8D 68 A1",
        "status": "ok"
    },
    "ValidateDirectChallengeCode": {
        "old_needle_partial": "ValidateDirectChallengeCode",
        "new_needle": "4C 8B DC 48 83 EC 68 48 8D 05 ?? ?? ?? ?? 45 33 C9 49 89 43 E8",
        "status": "ok"
    },
    "ForceButtonsDown": {
        "old_needle_partial": "ForceButtonsDown", 
        "new_needle": "48 83 EC 58 C6 44 24 38 00 48 8D 05 20 70 9A 00 48 89 44 24 30 4C 8D 0D B4 15 B7 01 F 28 44 24 30",
        "status": "ok"
    },
    "pPlantedC4s": {
        "old_needle_partial": "pPlantedC4s",
        "new_needle": "48 89 5C 24 18 48 89 74 24 20 57 48 83 EC 20 8B 51 3C",
        "status": "ok"
    },
    "WeaponUpdateSkin": {
        "old_needle_partial": "WeaponUpdateSkin",
        "new_needle": "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D 85 65 41 02 89 44 24 30 F 57 C0 66 89 44 24 35",
        "status": "ok"
    },
    "GetClientSystem": {
        "old_needle_partial": "GetClientSystem",
        "new_needle": "4C 63 C3 0F 94 C2 49 C1 E0 02 FF 15 ?? ?? ?? ?? 8B 4F 14 48",
        "status": "ok"
    },
    "pSensitivity": {
        "old_needle_partial": "pSensitivity",
        "new_needle": "40 55 48 8D AC 24 60 FE FF FF 48 81 EC A0 02 00 00 33 C9",
        "status": "ok"
    },
    "SetBodyGroup_inv": {
        "old_needle_partial": "SetBodyGroup_inv",
        "new_needle": "48 89 6C 24 20 57 48 83 EC 60 0F B6 42 18 48 8B FA 48 8B E9 3C 1E 74 5C 3C 02",
        "status": "ok"
    },
    "inventory_85D20F88": {
        "old_needle_partial": "inventory_85D20F88",
        "new_needle": "85 D2 0F 88 ?? ?? ?? ?? 48 89 5C 24",
        "status": "ok"
    },
}

print("Patterns to update:")
for name, info in updates.items():
    print(f"  {name}: {info['status']}")
print(f"\nTotal: {len(updates)} patterns to apply")
