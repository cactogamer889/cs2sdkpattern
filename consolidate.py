"""
Consolidate all subagent results and rebuild.
"""
import re

with open('src/patterns/database.rs', encoding='utf-8') as f:
    content = f.read()

names = set(re.findall(r'name:"([^"]+)"', content))

# Patterns confirmed working by subagents
confirmed = {
    'SendMovePacket': 'engine2.dll',
    'SetSignonState': 'engine2.dll', 
    'ProcessServerInfo': 'engine2.dll',
    'Engine_GetLevelNameShort': 'engine2.dll',
    'Engine_LoadGameInfo': 'engine2.dll',
    'Engine_NetTimeoutDisconnect': 'engine2.dll',
    'Engine_NetworkGameClient_SetSignonState': 'engine2.dll',
    'GetScreenAspectRatio': 'engine2.dll',
    'pSceneSystem': 'scenesystem.dll',
    'DrawAggregateObject': 'scenesystem.dll',
    'UpdateLightObject': 'scenesystem.dll',
    'GetVertexShaderInputSignature': 'materialsystem2.dll',
    'LoadShadersAndSetupModes': 'materialsystem2.dll',
    'FindOrCreateStaticComboData_CacheGate': 'materialsystem2.dll',
    'ProcessInput': 'client.dll',
    'SetBodyGroup_inv': 'client.dll',
    'pPlantedC4s': 'client.dll',
    'pSensitivity': 'client.dll',
    'inventory_85D20F88': 'client.dll',
    'BotNavIgnore': 'server.dll',
}

print("=== CONFIRMED WORKING ===")
for name in sorted(confirmed.keys()):
    status = "OK" if name in names else "MISSING FROM DB"
    print(f"  {name} ({confirmed[name]}): {status}")

print(f"\n=== STILL FAILING ===")
# Get failures from dump
import subprocess
result = subprocess.run(['python', '-c', """
import re
with open('dump_all.txt', encoding='utf-8') as f:
    log = f.read()
failures = set()
for m in re.finditer(r'outdated pattern:\\s+(\\w+)', log):
    failures.add(m.group(1))
for f in sorted(failures):
    print(f'  {f}')
"""], capture_output=True, text=True, cwd='D:\\\\projetos\\\\abandonados\\\\cheats\\\\CHEATS\\\\RAGE\\\\cs2-universal-offsets')
print(result.stdout)
