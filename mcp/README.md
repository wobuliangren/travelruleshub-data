# Travel Rules Hub — MCP Server

An MCP (Model Context Protocol) server that gives AI assistants access to
Travel Rules Hub's dual-source-verified travel rules: Nepal trekking
permits, Everest Base Camp and Annapurna Circuit costs, Sri Lanka ETA and
gorilla permits, plus the verified change log.

**Design: the server reads bundled data.** It loads `../data/rules.json`
and `../data/changes.json` (a snapshot of the site's public data file and
change log) at call time and makes no network calls, so it works offline.
When the site's data is updated, refresh the `data/` snapshot; the server
itself needs no change. The live site is always canonical:
https://travelruleshub.com/data/rules.json

## Tools

| Tool | What it does |
|---|---|
| `list_rules` | All verified rules (id, topic, page, fact, sources, verified date). Optional `query` substring filter on topic/fact (e.g. `TIMS`, `Mustang`, `Khumbu`) and `limit` (default 20). Also returns the `not_verified_yet` list — items that are not settled facts. |
| `get_rule` | One rule by exact id (e.g. `nepal-tims-card`, `nepal-upper-mustang`, `nepal-ebc-permit-total`) or by a route/topic substring (e.g. `mustang`, `khumbu`). An ambiguous substring returns the matches to disambiguate; an unknown id returns the available ids. |
| `list_changes` | The verified change log, newest first (optional `limit`, default 10). |

## Run

```bash
python3 server.py
```

- Transport: stdio, JSON-RPC 2.0, protocol version 2024-11-05.
- Requirements: Python 3.9+; no third-party packages.
- Environment: `TRAVELRULESHUB_DATA_DIR` overrides the data directory
  (default `../data` relative to this file).

## Client config (example)

```json
{
  "mcpServers": {
    "travelruleshub": {
      "command": "python3",
      "args": ["/path/to/travelruleshub-data/mcp/server.py"]
    }
  }
}
```

## Registry

`server.json` in this directory is the manifest for the official MCP registry
(`io.github.wobuliangren/travelruleshub`, PyPI package `travelruleshub-mcp`
1.0.0). Status: GitHub repository
[`wobuliangren/travelruleshub-data`](https://github.com/wobuliangren/travelruleshub-data)
is live; the PyPI package `travelruleshub-mcp` 1.0.0 is live; the Registry
entry is live (status active, isLatest true, published 2026-12-09, v1.0.0
packages-only); the remote endpoint is https://travelruleshub-mcp.pages.dev/mcp
(streamable-http, 4 tools). `server.json` v1.0.1 adds that endpoint under
`remotes` and is validated, pending the next registry publish; the ChatGPT app
was submitted for review on 2026-12-09 (In review, app
`plugin_asdk_app_6b1921385008819194d561ee1e75dd0a`).

## Licence

Code: MIT. Data: CC BY 4.0 (attribution to travelruleshub.com).
