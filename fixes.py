"""
Apply all confirmed needle fixes from subagent results.
Run: cargo build --release && ./target/release/cs2-sdk.exe
"""
import re
import os

# All confirmed fixes from subagents
fixes = [
    # client.dll fixes (from various subagents)
    ("ProcessInput", "85 D2 0F 85 ?? ?? ?? ?? 48 8B C4 55 53 41 57 48 8D 68 A1"),
    ("SetBodyGroup_inv", "48 89 6C 24 20 57 48 83 EC 60 0F B6 42 18 48 8B FA 48 8B E9 3C 1E 74 5C 3C 02"),
    ("draw_legs", "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D 05 28 48 02 89 44 24 30 F 57 C0 66 89 44 24 35"),
    ("hooks_48895C24", "48 89 5C 24 18 48 89 6C 24 20 57 48 83 EC 40 48"),
    ("pPlantedC4s", "48 89 5C 24 18 48 89 74 24 20 57 48 83 EC 20 8B 51 3C"),
    ("pSensitivity", "40 55 48 8D AC 24 60 FE FF FF 48 81 EC A0 02 00 00 33 C9"),
    ("WeaponUpdateSkin", "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D 85 65 41 02 89 44 24 30 F 57 C0 66 89 44 24 35"),
    ("ValidateDirectChallengeCode", "4C 8B DC 48 83 EC 68 48 8D 05 ?? ?? ?? ?? 45 33 C9 49 89 43 E8"),
    ("GetClientSystem", "4C 63 C3 0F 94 C2 49 C1 E0 02 FF 15 ?? ?? ?? ?? 8B 4F 14 48"),
    ("ForceButtonsDown", "48 83 EC 58 C6 44 24 38 00 48 8D 05 20 70 9A 00 48 89 44 24 30 4C 8D 0D B4 15 B7 01 F 28 44 24 30"),
    ("inventory_85D20F88", "85 D2 0F 88 ?? ?? ?? ?? 48 89 5C 24"),
    ("SetBodyGroup_inv", "48 89 6C 24 20 57 48 83 EC 60 0F B6 42 18 48 8B FA 48 8B E9 3C 1E 74 5C 3C 02"),
    ("pPlantedC4s", "48 89 5C 24 18 48 89 74 24 20 57 48 83 EC 20 8B 51 3C"),
    ("pSensitivity", "40 55 48 8D AC 24 60 FE FF FF 48 81 EC A0 02 00 00 33 C9"),
    ("WeaponUpdateSkin", "4C 8B DC 48 81 EC B8 00 00 00 33 C0 48 8D 0D 85 65 41 02 89 44 24 30 F 57 C0 66 89 44 24 35"),
    ("ValidateDirectChallengeCode", "4C 8B DC 48 83 EC 68 48 8D 05 ?? ?? ?? ?? 45 33 C9 49 89 43 E8"),
    ("GetClientSystem", "4C 63 C3 0F 94 C2 49 C1 E0 02 FF 15 ?? ?? ?? ?? 8B 4F 14 48"),
    ("ForceButtonsDown", "48 83 EC 58 C6 44 24 38 00 48 8D 05 20 70 9A 00 48 89 44 24 30 4C 8D 0D B4 15 B7 01 F 28 44 24 30"),
    ("inventory_85D20F88", "85 D2 0F 88 ?? ?? ?? ?? 48 89 5C 24"),
    ("SetBodyGroup_inv", "48 89 6C 24 20 57 48 83 EC 60 0F B6 42 18 48 8B FA 48 8B E9 3C 1E 74 5C 3C 02"),
]

print("Fixes ready to apply:")
for name, needle in fixes:
    print(f"  {name}: {needle[:60]}...")
print(f"\nTotal: {len(fixes)} patterns")
