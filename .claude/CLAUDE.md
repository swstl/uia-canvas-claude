# uia-canvas-claude

Claude Code plugin + marketplace. `plugins/canvas/canvas_mcp.py` (PEP 723 uv script): browser login → session cookies → Canvas REST API, as CLI and stdio MCP server. `plugins/canvas/skills/canvas/`: one .md per Canvas page. Only `plugins/canvas/` is installed.

## Rules
- `.githooks/` scans commits and pushes for credentials. Enable per clone: `git config core.hooksPath .githooks`. Never `--no-verify`.
- The repo is public: no personal data, real course/user ids, cookies or absolute paths in tracked files. Use the made-up code "IKT999" in examples.
- `.claude/hooks/push-on-stop.sh` is an optional Stop hook (commit and push before Claude stops). Enable it per machine in `.claude/settings.local.json`; it is not on by default.

## Project memory
- .claude/notes/login-flow.md: UiA login chain (Feide → Microsoft), selectors, what headless can and cannot do
- .claude/notes/mcp-sdk.md: MCP Python SDK v2 API facts used here
- .claude/notes/plugin.md: plugin/marketplace layout, tool name, validate + smoke-test commands
- .claude/notes/errors.md: fixed errors (search it, do not read it whole)
- .claude/notes/preferences.md: how the user wants this project handled
