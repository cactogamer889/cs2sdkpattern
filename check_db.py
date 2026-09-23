import re
with open('src/patterns/database.rs', encoding='utf-8') as f:
    c = f.read()
names = set(re.findall(r'name:"([^"]+)"', c))
for p in ['SendMovePacket','SetSignonState','ProcessServerInfo','Engine_GetLevelNameShort','Engine_LoadGameInfo','Engine_NetTimeoutDisconnect','Engine_NetworkGameClient_SetSignonState','GetScreenAspectRatio','pSceneSystem','DrawAggregateSceneObjectArray','UpdateLightObject','ProcessInput','SetBodyGroup_inv','pPlantedC4s','pSensitivity','inventory_85D20F88','BotNavIgnore']:
    print(f'{p}: {"OK" if p in names else "MISSING"}')
