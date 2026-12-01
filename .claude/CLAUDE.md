# uia-canvas-claude

Claude Code plugin + marketplace. `plugins/canvas/canvas_mcp.py` (PEP 723 uv script): browser login → session cookies → Canvas REST API, as CLI and stdio MCP server. `plugins/canvas/skills/canvas/`: one .md per Canvas page. Only `plugins/canvas/` is installed.

## Rules
- Commit and push after every change (`.claude/hooks/push-on-stop.sh` Stop hook enforces it in sessions started in this repo; do it by hand from other sessions).
- `.githooks/` scans commits and pushes for credentials. Enable per clone: `git config core.hooksPath .githooks`. Never `--no-verify`.

## Project memory
- .claude/notes/login-flow.md: UiA login chain (Feide → Microsoft), selectors, what headless can and cannot do
- .claude/notes/mcp-sdk.md: MCP Python SDK v2 API facts used here
- .claude/notes/plugin.md: plugin/marketplace layout, tool name, validate + smoke-test commands
- .claude/notes/errors.md: fixed errors (search it, do not read it whole)
- .claude/notes/preferences.md: how the user wants this project handled
