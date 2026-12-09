# Travel Rules Hub — Open Dataset & MCP Server

**Check the rule before you book — as data.**

This repository is the public dataset mirror of
**[travelruleshub.com](https://travelruleshub.com)** — an independent
travel-rules database for Western tourists: Nepal trekking permits, Everest
Base Camp and Annapurna Circuit costs, Sri Lanka ETA, and Rwanda/Uganda
gorilla permits.

Every record is checked against at least two independent official or
authoritative sources before publication. Claims that cannot be
dual-verified are excluded from the rules and listed separately as
`not_verified_yet` (currently: the Upper Dolpa fee conflict, the TIMS
validity period, and 13% VAT on park fees). Full method:
https://travelruleshub.com/method/

## Data

| File | Contents |
|---|---|
| [`data/rules.json`](data/rules.json) | The 11 verified rules: id, topic, page URL, fact, official sources, per-record last-verified date — plus the `not_verified_yet` list. Verbatim copy of https://travelruleshub.com/data/rules.json, verified 2026-12-09. |
| [`data/rules.csv`](data/rules.csv) | The same 11 rules, flattened for spreadsheets. |
| [`data/changes.json`](data/changes.json) | The verified change log from the site (new rule pages, fee updates), newest first. |

This repository is a **snapshot mirror**. The live site is canonical and
always current; if this snapshot and the site ever disagree, the site wins.

## Live data (always current)

- https://travelruleshub.com/data/rules.json
- https://travelruleshub.com/changelog/
- https://travelruleshub.com/llms.txt

## MCP server

[`mcp/`](mcp/) contains a zero-dependency Model Context Protocol server
(`mcp/server.py`, Python 3.9+, stdio) that exposes this dataset to AI
assistants: `list_rules`, `get_rule`, `list_changes`. It reads the bundled
`data/` files and makes no network calls. See
[`mcp/README.md`](mcp/README.md) for tools and client configuration, and
[`mcp/server.json`](mcp/server.json) for the MCP registry manifest
(`io.github.wobuliangren/travelruleshub`).

## Licence

- **Data: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)** — reuse
  freely with attribution to travelruleshub.com and a link back.
- **Code (`mcp/server.py`): MIT.**

## Citation

Travel Rules Hub. "Nepal Trekking Permits, Everest Base Camp and Annapurna
Circuit Rules." https://travelruleshub.com — dataset last verified
2026-12-09 (each record carries its own last-verified date; see the data
files).

## Status

Built locally 2026-12-09. The GitHub repository
(`wobuliangren/travelruleshub-data`) has **not** been created yet and the
PyPI package (`travelruleshub-mcp`) has **not** been registered; both need
the site owner before this mirror can be published or submitted to any
directory.
