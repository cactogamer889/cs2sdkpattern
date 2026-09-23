import json

with open('target/release/include/Patterns/patterns.json', encoding='utf-8') as f:
    data = json.load(f)

targets = ['SetDynamicAttributeValue_raw', 'pMainMenuPanel', 'SetTraceInit', 'TraceToExit', 
           'GetMapBspName', 'SetAttribute', 'SetModel', 'CTakeDamageInfo', 'trace_bullet_data_init',
           'weapon_get_entity_index']

for p in data.get('patterns', []):
    if p['name'] in targets:
        pattern = p.get('pattern', '')
        synth = p.get('pattern_synth', '')
        bytes_resolved = p.get('bytes', '')
        print(f"=== {p['name']} ({p['module']}) ===")
        print(f"  needle:  {pattern[:120]}")
        print(f"  synth:   {synth[:120] if synth else 'N/A'}")
        print(f"  bytes:   {bytes_resolved[:120] if bytes_resolved else 'N/A'}")
        print()
