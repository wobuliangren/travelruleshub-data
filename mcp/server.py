#!/usr/bin/env python3
"""Travel Rules Hub MCP server.

Exposes the site's dual-source-verified travel rules (Nepal trekking
permits, Everest Base Camp, Annapurna Circuit, Sri Lanka ETA, gorilla
permits) as MCP tools. Data is bundled in ../data/ (a snapshot of the
site's public data file https://travelruleshub.com/data/rules.json and
its change log) so the server works offline; it makes no network calls.

Every rule is checked against two independent official or authoritative
sources before publication and carries its own last-verified date.
Things that could not be dual-verified are listed in the data file under
"not_verified_yet" and are never presented as settled facts.

Transport: stdio (JSON-RPC 2.0), protocol version 2024-11-05.
Requires: Python 3.9+, no third-party packages.

Run:  python3 server.py
Env:  TRAVELRULESHUB_DATA_DIR  override the data directory
      (default: ../data relative to this file).
"""
import json
import os
import sys

def _resolve_data_dir():
    env = os.environ.get("TRAVELRULESHUB_DATA_DIR")
    if env:
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    for candidate in (os.path.join(here, "..", "data"),
                      os.path.join(here, "data")):
        if os.path.isfile(os.path.join(candidate, "rules.json")):
            return candidate
    return os.path.join(here, "..", "data")


DATA_DIR = _resolve_data_dir()

TOOLS = [
    {
        "name": "list_rules",
        "description": "List Travel Rules Hub's dual-source-verified travel rules (Nepal trekking permits, Everest Base Camp, Annapurna Circuit). Each rule carries its fact, official sources, page URL and last-verified date. Optionally filter by a substring of the topic or fact, e.g. 'TIMS', 'Mustang', 'Khumbu'.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Optional case-insensitive substring filter on topic and fact."},
                "limit": {"type": "integer", "description": "Maximum number of rules to return (default 20)."},
            },
        },
    },
    {
        "name": "get_rule",
        "description": "Get one verified travel rule by its id (e.g. 'nepal-tims-card', 'nepal-upper-mustang', 'nepal-ebc-permit-total') or by a route/topic substring (e.g. 'mustang', 'khumbu', 'annapurna'). An exact id always wins; a substring matching more than one rule returns the list of matches to disambiguate.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "rule": {"type": "string", "description": "Rule id or route/topic substring."}
            },
            "required": ["rule"],
        },
    },
    {
        "name": "list_changes",
        "description": "List verified Travel Rules Hub changes from the site change log (newest first): new rule pages, fee updates, corrections. Optionally limit the number of entries.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "limit": {"type": "integer", "description": "Maximum number of changes to return (default 10)."}
            },
        },
    },
]


def load_json(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def tool_list_rules(args):
    data = load_json("rules.json")
    rules = data["rules"]
    query = ((args or {}).get("query") or "").strip().lower()
    if query:
        rules = [r for r in rules
                 if query in r["topic"].lower() or query in r["fact"].lower()]
    limit = int((args or {}).get("limit", 20))
    return {"site": data["site"], "url": data["url"], "method": data["method"],
            "verified": data["verified"], "count": len(rules),
            "rules": rules[:limit],
            "not_verified_yet": data["not_verified_yet"]}


def tool_get_rule(args):
    data = load_json("rules.json")
    rules = data["rules"]
    q = ((args or {}).get("rule") or "").strip()
    if not q:
        return {"error": "Missing required argument 'rule'.",
                "available_ids": [r["id"] for r in rules]}
    exact = [r for r in rules if r["id"] == q]
    if exact:
        return exact[0]
    ql = q.lower()
    matches = [r for r in rules
               if ql in r["id"].lower() or ql in r["topic"].lower()]
    if not matches:
        return {"error": f"No rule matches '{q}'.",
                "available_ids": [r["id"] for r in rules]}
    if len(matches) == 1:
        return matches[0]
    return {"note": f"'{q}' matches {len(matches)} rules; call again with the exact id.",
            "matches": [{"id": r["id"], "topic": r["topic"]} for r in matches]}


def tool_list_changes(args):
    data = load_json("changes.json")
    limit = int((args or {}).get("limit", 10))
    entries = sorted(data["entries"], key=lambda e: e["date"], reverse=True)[:limit]
    return {"site": data["site"], "url": data["url"], "entries": entries}


TOOL_FUNCS = {
    "list_rules": tool_list_rules,
    "get_rule": tool_get_rule,
    "list_changes": tool_list_changes,
}


def reply(msg_id, result=None, error=None):
    out = {"jsonrpc": "2.0", "id": msg_id}
    if error is not None:
        out["error"] = error
    else:
        out["result"] = result
    sys.stdout.write(json.dumps(out) + "\n")
    sys.stdout.flush()


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        method = msg.get("method", "")
        msg_id = msg.get("id")
        if method == "initialize":
            reply(msg_id, {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "travelruleshub", "version": "1.0.0"},
            })
        elif method == "notifications/initialized":
            continue
        elif method == "ping":
            reply(msg_id, {})
        elif method == "tools/list":
            reply(msg_id, {"tools": TOOLS})
        elif method == "tools/call":
            params = msg.get("params", {})
            name = params.get("name")
            func = TOOL_FUNCS.get(name)
            if func is None:
                reply(msg_id, error={"code": -32602, "message": f"Unknown tool: {name}"})
                continue
            try:
                result = func(params.get("arguments") or {})
                reply(msg_id, {"content": [{"type": "text", "text": json.dumps(result, ensure_ascii=False, indent=2)}]})
            except Exception as exc:  # surface data errors to the client, never crash
                reply(msg_id, {"content": [{"type": "text", "text": json.dumps({"error": f"Data read failed: {exc}"})}],
                               "isError": True})
        elif msg_id is not None:
            reply(msg_id, error={"code": -32601, "message": f"Method not found: {method}"})


if __name__ == "__main__":
    main()
