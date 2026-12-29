---
license: cc-by-4.0
task_categories:
  - tabular-classification
  - tabular-regression
  - question-answering
language:
  - en
pretty_name: RunsBy.ai AI Business Revenue & Autonomy Levels Dataset
tags:
  - ai-businesses
  - mrr
  - autonomy-levels
  - mcp
  - open-data
size_categories:
  - n<1K
---

# RunsBy.ai Open Data & MCP Server
[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-tommyturbotech-runsby-open-data-35588ce3/badge.svg)](https://www.tensorblock.co/mcp/servers/github-tommyturbotech-runsby-open-data-35588ce3)


Open CC BY 4.0 dataset and free, read-only Model Context Protocol (MCP) server for tracked AI businesses, verified vs. founder-reported revenue, and RunsBy Autonomy Levels (A0 to A5) from [RunsBy.ai](https://www.runsby.ai/).

Refreshed from the live public feeds on [runsby.ai](https://www.runsby.ai/mcp/); this snapshot describes the files published on **2026-12-22**.

- **Hosted Remote MCP Endpoint:** `https://www.runsby.ai/mcp` (Streamable HTTP, JSON-RPC 2.0, stateless, zero auth)
- **Interactive Docs:** [https://www.runsby.ai/mcp/](https://www.runsby.ai/mcp/)
- **Autonomy Standard:** [https://www.runsby.ai/standard/](https://www.runsby.ai/standard/)
- **Zenodo Archive:** [https://zenodo.org/records/25472209](https://zenodo.org/records/25472209)
- **Kaggle Dataset:** [auralogicinc/runsby-ai-business-autonomy-ledger](https://www.kaggle.com/datasets/auralogicinc/runsby-ai-business-autonomy-ledger)
- **License:** CC BY 4.0 for data (`data/*`); MIT for code (`mcp/*`). Attribution: `RunsBy.ai (https://www.runsby.ai)`.


## Glama MCP Directory & Inspector

[![RunsBy.ai MCP server](https://glama.ai/mcp/servers/TommyTurboTech/runsby-open-data/badge)](https://glama.ai/mcp/servers/TommyTurboTech/runsby-open-data)
[![RunsBy.ai MCP connector](https://glama.ai/mcp/connectors/ai.runsby.www/runsby-mcp/badges/score.svg)](https://glama.ai/mcp/connectors/ai.runsby.www/runsby-mcp)

Try the RunsBy.ai MCP server online before installing via our [Glama MCP Server listing](https://glama.ai/mcp/servers/TommyTurboTech/runsby-open-data) or [Glama Remote Connector listing](https://glama.ai/mcp/connectors/ai.runsby.www/runsby-mcp):

- Browse all 7 read-only tools and check the server's quality score
- Test live tool calls in your browser using [Glama MCP Inspector](https://glama.ai/mcp/inspector)
- Verified on the [Official MCP Registry](https://registry.modelcontextprotocol.io/v0.1/servers?search=ai.runsby.www) (`ai.runsby.www/runsby-mcp`)
## Remote MCP Quickstart (Zero Auth)

Connect any MCP-compatible client directly to `https://www.runsby.ai/mcp`. No API key, sign-up, or OAuth login is required. All 7 tools are read-only (`readOnlyHint: true`) with CORS enabled.

### Cursor (`.cursor/mcp.json` or `~/.cursor/mcp.json`)

```json
{
  "mcpServers": {
    "runsby": {
      "url": "https://www.runsby.ai/mcp"
    }
  }
}
```

### Claude.ai & Claude Desktop

In **Claude.ai** (`Settings -> Connectors -> Add custom connector`), enter `https://www.runsby.ai/mcp` with Authentication set to None.

In **Claude Desktop** (`claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "runsby": {
      "url": "https://www.runsby.ai/mcp"
    }
  }
}
```

### ChatGPT (Developer Mode / Custom MCP Connector)

In `Settings -> Apps & Connectors -> Create`, paste `https://www.runsby.ai/mcp` with Authentication set to None:

```json
{
  "name": "RunsBy.ai",
  "url": "https://www.runsby.ai/mcp",
  "transport": "streamable-http",
  "authentication": "none"
}
```

### Cline (`cline_mcp_settings.json`)

```json
{
  "mcpServers": {
    "runsby": {
      "type": "streamableHttp",
      "url": "https://www.runsby.ai/mcp",
      "disabled": false,
      "autoApprove": [
        "list_levels",
        "get_level",
        "level_counts",
        "search_ai_businesses",
        "get_business_revenue",
        "get_revenue_benchmarks",
        "compare_ai_businesses"
      ]
    }
  }
}
```

### Quick `curl` Smoke Test

```bash
curl -sS -X POST https://www.runsby.ai/mcp \
  -H "Content-Type: application/json" \
  -H "Mcp-Protocol-Version: 2025-06-18" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_revenue_benchmarks","arguments":{"section":"summary"}}}'
```

## Available Read-Only MCP Tools (7)

Both the hosted Streamable HTTP server (`https://www.runsby.ai/mcp`) and the local Python stdio script (`mcp/runsby_levels_mcp.py`) expose the same 7 tools:

| Tool | Parameters | Description |
|---|---|---|
| `list_levels` | `level`, `current_only` | List businesses graded on RunsBy Autonomy Levels (A0 Human-run to A5 Self-running), with evidence grade and current status. |
| `get_level` | `slug` (required) | Retrieve one business's autonomy level, grade, build mark, hands, rated/expiry dates, and public evidence links. |
| `level_counts` | none | Return today's counts per autonomy level, expired grades, and not-graded listings. |
| `search_ai_businesses` | `query`, `category`, `level`, `min_mrr`, `max_mrr`, `model`, `pricing_model`, `openclaw`, `solo_only`, `verified_only`, `include_holds`, `limit` | Search and filter tracked AI businesses by keyword, category, autonomy level, MRR range, AI model/provider, pricing model, OpenClaw flag, solo founder flag, or verified status. |
| `get_business_revenue` | `slug` (required) | Look up one business by slug for MRR/ARR/30-day/total revenue, verification tier, hold/source notes, pricing model, AI stack, autonomy level, and canonical URL. |
| `get_revenue_benchmarks` | `section`, `category`, `model` | Return live aggregate benchmarks by summary, category, autonomy level (A0 to A5), pricing model, AI model provider, solo vs. team, and OpenClaw. |
| `compare_ai_businesses` | `slugs` (required, 2 to 5) | Compare 2 to 5 AI businesses side by side on revenue, verification status, autonomy level, pricing model, AI stack, and flags. |

## Local Stdio Fallback (`mcp/runsby_levels_mcp.py`)

If your MCP client only supports local stdio servers, run [`mcp/runsby_levels_mcp.py`](mcp/runsby_levels_mcp.py). It requires **Python 3.8+** and uses the **Python standard library only** (zero `pip` dependencies):

```json
{
  "mcpServers": {
    "runsby-levels": {
      "command": "python3",
      "args": ["/path/to/runsby-open-data/mcp/runsby_levels_mcp.py"]
    }
  }
}
```

Optional environment variables for testing against a local mirror:

- `RUNSBY_DATA_BASE`: base URL for `/data` (default: `https://www.runsby.ai/data`)
- `RUNSBY_LEVELS_BASE`: base URL for `/data/levels` (default: `https://www.runsby.ai/data/levels`)

## Verified Snapshot Stats (2026-12-22)

All figures below come directly from [`data/benchmarks.json`](data/benchmarks.json):

| Metric | Value |
|---|---|
| Total tracked AI businesses | 241 (238 active, 3 ended) |
| Run by AI | 25 |
| Graded on RunsBy Autonomy Levels | 100 total (98 current, 2 expired, 141 not graded) |
| Current grades by level | A0 Human-run: 74, A1 Assisted: 14, A2 Delegated: 9, A3 Supervised: 1, A4 Autonomous: 0, A5 Self-running: 0 |
| Verified MRR (open dashboards, tier A) | 3 businesses, $159,580.50 total MRR ($31,344.50 median) |
| Verified total revenue | 5 businesses, $290,509.16 total |
| Founder-reported fresh MRR | 27 businesses ($3,700.00 median) |
| Combined fresh MRR records | 30 businesses ($6,600.00 median) |
| All USD MRR records (incl. dated/holds) | 123 businesses ($8,491.00 median) |
| On-hold / stale listings flagged | 125 on hold, 121 stale |
| OpenClaw ecosystem businesses | 11 (3 run by AI, 8 ecosystem products) |

Top categories by listing count: Marketing (31), Dev tools (25), Content creation (24), Mobile apps (21), Productivity (20), Design (16), SaaS (16), Sales (12).

Top reported AI model ecosystems (multi-model stacks can overlap): Claude (41), OpenAI (32), Multi-model (25), Gemini (14), Grok (8).

## Methodology & Verification Rules

- **Verified vs. founder-reported separation:** Verified MRR totals count only open company revenue dashboards (tier A, not on hold, not excluded, USD). Founder-reported figures are never summed into verified totals and are labelled separately.
- **Autonomy grading rules:** A slug with no grade is `"Not graded"`, never `A0`. Expired grades (`current: false`) remain in the ledger for transparency but are excluded from current level counts.
- **Source links and dates:** Every listing carries explicit `verified`, `verified_mrr`, `revenue_status`, `on_hold`, and `updated_at` fields.

## File Inventory

| File | Live Public Feed | Description |
|---|---|---|
| `data/directory.json` | [https://www.runsby.ai/data/directory.json](https://www.runsby.ai/data/directory.json) | All 241 tracked AI businesses with MRR/ARR/total revenue, verification flags, pricing model, AI stack, OpenClaw/solo flags, and autonomy level. |
| `data/benchmarks.json` | [https://www.runsby.ai/data/benchmarks.json](https://www.runsby.ai/data/benchmarks.json) | Live aggregate statistics by summary, category, autonomy level (A0 to A5), pricing model, AI model provider, solo vs. team, and OpenClaw. |
| `data/levels-index.json` | [https://www.runsby.ai/data/levels/index.json](https://www.runsby.ai/data/levels/index.json) | All 100 graded listings (98 current, 2 expired) and per-level counts. |
| `mcp/runsby_levels_mcp.py` | [https://www.runsby.ai/mcp/runsby_levels_mcp.py](https://www.runsby.ai/mcp/runsby_levels_mcp.py) | Standalone Python 3.8+ stdlib-only stdio MCP server exposing all 7 read-only tools. |
| `server.json` | [https://www.runsby.ai/mcp/server.json](https://www.runsby.ai/mcp/server.json) | Official MCP Registry manifest (`ai.runsby/runsby`, v2.0.0). |
| `CITATION.cff` | Repository root | Citation File Format 1.2.0 metadata. |
| `LICENSE` | Repository root | Dual license: CC BY 4.0 for data (`data/*`) and MIT for code (`mcp/*`). |

## License

- **Data (`data/*`):** Licensed under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Attribution: `RunsBy.ai (https://www.runsby.ai)`.
- **Code (`mcp/*`):** Licensed under the MIT License. See [`LICENSE`](LICENSE) for full terms.

## Citation

If you use this dataset or MCP server in research, articles, or software, please cite it using [`CITATION.cff`](CITATION.cff):

> AuraLogic Inc. (2026). *RunsBy.ai AI Business Revenue & Autonomy Levels Dataset* (Version 2.0.0) [Data set]. RunsBy.ai. https://www.runsby.ai/ (CC BY 4.0)

```bibtex
@dataset{auralogic_runsby_2026,
  author       = {{AuraLogic Inc.}},
  title        = {{RunsBy.ai AI Business Revenue \& Autonomy Levels Dataset}},
  year         = {2026},
  version      = {2.0.0},
  publisher    = {RunsBy.ai},
  url          = {https://www.runsby.ai/},
  note         = {GitHub mirror: https://github.com/TommyTurboTech/runsby-open-data. License: CC BY 4.0}
}
```
