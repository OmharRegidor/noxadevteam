---
name: codebase-graph
description: This skill should be used whenever an agent needs to understand how an existing codebase fits together before planning, building, fixing or reviewing it, when Graphify is installed. Builds or refreshes a local knowledge graph of the code with Graphify (code-only, on the machine, no API key) and queries it for structure, call paths, what a change reaches, and the tests linked to a symbol, instead of grepping file by file. Used by Bryl (codebase map, plan), Omhar (design, impact), Franco (root cause, regression reach, tests), Custodio (tracing input to storage, finding unguarded routes) and the code-reuse-auditor. Falls back to normal search when Graphify is missing. Triggers on 'graphify', 'knowledge graph', 'code graph', 'how does X connect to Y', 'what calls this', 'what breaks if I change', 'impact of a change', 'map the codebase'.
---

# Codebase Graph (Graphify)

[Graphify](https://github.com/Graphify-Labs/graphify) (`graphifyy` on PyPI, MIT) turns a
repository into a knowledge graph: every function, class and file, and how they call, import
and reference each other. Agents ask the graph structural questions and get the answer with
source files and lines, instead of reading dozens of files to find out.

**The graph is a map, not the code.** Read the cited file before acting on an answer. Graphify
marks each relationship as found in the code or inferred; trust the found ones, check the
inferred ones. An empty answer means "not in the graph", not "does not exist": search the code
before concluding something is missing.

## Is it available?

Run `graphify --version`. Two ways to use it:
- **CLI** (always, once installed): `graphify query`, `explain`, `path`, `affected`.
- **MCP tools** `mcp__graphify__*` (when the user connected the local server): `query_graph`,
  `get_node`, `get_neighbors`, `get_community`, `god_nodes`, `graph_stats`, `shortest_path`,
  `list_prs`, `get_pr_impact`, `triage_prs`. Call `graph_stats` first.

**Not installed:** write `graph: not available` in your report and use normal search
(Grep, Glob, an Explore agent). Never install it yourself, and never ask in the middle of a
build. The setup is below, for the user.

**Local only.** Use the local graph. The hosted Graphify Cloud server
(`https://api.graphify.com/mcp`) uploads the code to a third party: use it only when the user
set it up for this project themselves.

## Build or refresh the graph (the orchestrator, at the start of a run)

```
graphify extract . --code-only     # first time: parses code locally with tree-sitter, no model, no API key
graphify update .                  # later runs: re-extracts only changed files
```

- Run it from the project root, once at the start of a pipeline, after `noxa-memory` read.
  In the verify loop, run `graphify update .` again after each FIX round so later lanes see the
  fixed code.
- Pipelines use **code-only** extraction: nothing leaves the machine. Semantic extraction of
  documents (`/graphify .`, or `extract --backend ...`) sends content to a model; run it only
  when the user asks.
- Make sure the project's `.gitignore` has a `graphify-out/` line (add it if not). The graph
  holds source-derived text and is rebuilt per clone.
- Read-only review commands (`/noxadevteam`, `/bryl`, `/omhar`, `/custodio`, `/franco` in
  review) only **query** an existing graph; they do not build one. No graph: normal search.

## Ask it (each agent)

```
graphify query "how does a booking reach the database?" --budget 1500
graphify query "request validation" --dfs --budget 1500     # trace one path deep
graphify explain "createBooking"                             # a symbol and its neighbours
graphify path "POST /api/bookings" "bookings"               # how A reaches B
graphify affected "createBooking"                            # what depends on it
```

Keep `--budget` at 2000 or under; raise it only when the output says `TRUNCATED`.

| Agent | Use it for |
|---|---|
| **Bryl** | Codebase Mapping Mode and planning: `GRAPH_REPORT.md` and `god_nodes` for the central parts, communities for the real module boundaries, `affected` on each file the plan touches to size the change and list the critical flows to regression-test. |
| **Omhar** | Before changing a function, schema or route: `affected` and `explain` to see every caller; `path` to follow a request from route to table. |
| **Franco** | Mode D root cause: `path` from the symptom to its source. Regression reach: `affected` on each changed symbol picks which existing flows to re-drive. `query "tests for X"` for linked tests. |
| **Custodio** | Trace user input: `path` from each route or form handler to the database and to any raw HTML or shell sink. Find admin or internal routes and check each path passes an auth check. List writes that move money or stock for the idempotency check. |
| **code-reuse-auditor** | `query` for an existing component, hook or util before writing a new one. |
| **Jazelei** | Before changing a shared component: `affected` to see every screen that uses it. |

Cite what you used: `graph: query "<question>" -> <file:line>`.

## Setup (for the user, once per machine)

Graphify needs Python 3.10 or newer; `uv` brings its own Python, so it works even when the
system Python is older:

```
brew install uv                        # or: curl -LsSf https://astral.sh/uv/install.sh | sh
uv tool install "graphifyy[mcp]"
graphify install --platform claude     # registers the /graphify skill and its PreToolUse hook
```

Optional, per project: `graphify hook install` (refreshes the graph after each commit), and the
MCP server for structured tool calls:
`claude mcp add --transport stdio graphify -- graphify-mcp /absolute/path/to/repo/graphify-out/graph.json`.

Source: [docs.graphify.com](https://docs.graphify.com) (quickstart, Claude Code integration,
MCP overview, MCP tool reference), checked 18 October 2026, package version 0.9.92.
