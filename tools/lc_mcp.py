import json, urllib.request


def call(tool, args, timeout=90):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": tool, "arguments": args}}).encode()
    req = urllib.request.Request("http://127.0.0.1:13339/mcp", data=body,
                                 headers={"Content-Type": "application/json",
                                          "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read().decode()
    if raw.lstrip().startswith(("event:", "id:", "data:")):
        raw = "".join(l[5:].strip() for l in raw.splitlines() if l.startswith("data:"))
    j = json.loads(raw)
    if "error" in j:
        return "ERROR: " + json.dumps(j["error"])
    res = j.get("result", {})
    parts = []
    for c in res.get("content", []):
        if c.get("type") == "text":
            parts.append(c["text"])
    if not parts and res:
        parts.append(json.dumps(res))
    return "\n".join(parts)
