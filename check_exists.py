import re

with open('src/patterns/database.rs', encoding='utf-8') as f:
    content = f.read()

names = re.findall(r'name:\s*"([^"]+)"', content)
print(f'Total patterns in DB: {len(names)}')

checks = ['SendMovePacket', 'SetSignonState', 'ProcessServerInfo', 'Engine_GetLevelNameShort', 
          'Engine_LoadGameInfo', 'Engine_NetTimeoutDisconnect', 'Engine_NetworkGameClient_SetSignonState',
          'GetScreenAspectRatio', 'Engine_HLTVClient_ExecuteStringCommand',
          'pSceneSystem', 'DrawAggregateSceneObjectArray', 'UpdateLightObject',
          'ProcessInput', 'SetBodyGroup_inv', 'pPlantedC4s', 'pSensitivity', 
          'inventory_85D20F88', 'BotNavIgnore']

for c in checks:
    if c in names:
        print(f'  {c}: EXISTS')
    else:
        print(f'  {c}: MISSING')
