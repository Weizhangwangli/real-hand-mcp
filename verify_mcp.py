#!/usr/bin/env python3
"""Limited public read-only MCP smoke test; stdlib only, no secrets."""
import json
import re
import urllib.request
import urllib.error

URL = "https://company-1084359.polsia.io/mcp"
VERSION = "2025-11-25"
SESSION = None
PROTOCOL = None
NEXT_ID = 0
EXPECTED = {"get_service_catalog", "get_city_starting_price"}


def rpc(method, params=None, notification=False):
    global SESSION, PROTOCOL, NEXT_ID
    message = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        message["params"] = params
    request_id = None
    if not notification:
        NEXT_ID += 1
        request_id = NEXT_ID
        message["id"] = request_id
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if SESSION:
        headers["Mcp-Session-Id"] = SESSION
    if PROTOCOL:
        headers["MCP-Protocol-Version"] = PROTOCOL
    req = urllib.request.Request(URL, json.dumps(message).encode("utf-8"), headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            SESSION = response.headers.get("Mcp-Session-Id", SESSION)
            if notification:
                if response.status not in (200, 202, 204):
                    raise RuntimeError("Notification rejected")
                return None
            ctype = response.headers.get("Content-Type", "")
            if "text/event-stream" in ctype:
                event = []
                while True:
                    line = response.readline(65537)
                    if not line:
                        break
                    line = line.decode("utf-8").rstrip("\r\n")
                    if line.startswith("data:"):
                        event.append(line[5:].lstrip())
                    elif not line and event:
                        parsed = json.loads("\n".join(event))
                        if parsed.get("id") == request_id:
                            reply = parsed
                            break
                        event = []
                else:
                    raise RuntimeError("SSE missing JSON-RPC response")
                if "reply" not in locals():
                    raise RuntimeError("SSE ended without matching response")
            else:
                raw = response.read(1024 * 1024 + 1)
                if len(raw) > 1024 * 1024:
                    raise RuntimeError("Response exceeded size limit")
                reply = json.loads(raw)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"{method}: HTTP {exc.code}") from None
    if reply.get("id") != request_id or "error" in reply:
        raise RuntimeError(f"{method}: JSON-RPC error or unmatched id")
    return reply["result"]


def tool(name, arguments):
    result = rpc("tools/call", {"name": name, "arguments": arguments})
    if result.get("isError"):
        raise RuntimeError(f"{name}: tool marked error")
    return result


def check():
    global PROTOCOL
    initialized = rpc("initialize", {
        "protocolVersion": VERSION, "capabilities": {},
        "clientInfo": {"name": "real-hand-public-smoke", "version": "0.1.0"}
    })
    PROTOCOL = initialized["protocolVersion"]
    print("PASS: MCP initialized, protocol", PROTOCOL)
    rpc("notifications/initialized", notification=True)
    tools = rpc("tools/list")["tools"]
    if {item["name"] for item in tools} != EXPECTED or len(tools) != 2:
        raise RuntimeError("Unexpected tool catalog; expected only two read-only tools")
    for item in tools:
        a = item.get("annotations", {})
        if a.get("readOnlyHint") is not True or a.get("destructiveHint") is not False:
            raise RuntimeError("Required read-only annotations missing")
    print("PASS: exactly two read-only tools discovered")
    catalog = tool("get_service_catalog", {})
    if not (catalog.get("structuredContent") or catalog.get("content")):
        raise RuntimeError("Empty service catalog")
    print("PASS: service catalog callable")
    for city in ("san-gabriel", "irvine"):
        result = tool("get_city_starting_price", {"city_id": city})
        # Verify city is present and that the server reports a numeric public price.
        # Report no raw payload or internal fields.
        serialized = json.dumps(result, ensure_ascii=False).lower()
        if not any(x in serialized for x in (city, city.replace("-", " "))):
            raise RuntimeError(f"{city}: city not confirmed in result")
        if not re.search(r'"(?:starting_price(?:_usd)?|price(?:_usd)?|amount(?:_usd)?|one_way_starting_price(?:_usd)?)"\s*:\s*\d+', serialized.replace('\\"', '"')) and not re.search(r'\$\s*\d+', serialized):
            raise RuntimeError(f"{city}: price not recognized")
        print(f"PASS: {city} lookup returned public price")
    unknown = tool("get_city_starting_price", {"city_id": "unknown-city"})
    if "manual_quote_required" not in json.dumps(unknown, ensure_ascii=False).lower():
        raise RuntimeError("Unknown city did not indicate manual quote required")
    print("PASS: unknown city requires manual quote")
    print("All read-only MCP smoke tests passed. No personal data or orders sent.")


if __name__ == "__main__":
    check()
