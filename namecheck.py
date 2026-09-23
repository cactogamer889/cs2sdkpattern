c = open('src/patterns/database.rs', encoding='utf-8').read()
names = ['ProcessServerInfo', 'SetSignonState', 'TerminateRound', 'OnVoteResult',
         'ProcessInput', 'SendNetMessage', 'ThinkReturn', 'ThirdPersonReset',
         'QueuePostDataUpdates', 'PerformBatchedInvalidatePhysicsRecursive',
         'MovementServices_CheckJumpButton', 'RenderViewLayer_Dispatch',
         'ApplyMaterialVarsForBatch', 'BuildTemplateMaterialFromFile',
         'FindOrCreateStaticComboData_CacheGate', 'GetVertexShaderInputSignature',
         'InitGfxObjects', 'LoadShadersAndSetupModes', 'SetSignonState']
for n in names:
    tag = 'EXACT' if ('name: "%s"' % n) in c else 'absent'
    print(n, tag, 'total_occurrences=%d' % c.count(n))
