# Plugin packaging

- Plugin lives in `plugins/canvas/` (manifest `plugins/canvas/.claude-plugin/plugin.json`, name `canvas`) so installs copy only it; the root `.claude-plugin/marketplace.json` (name `uia-canvas-claude`) points there with source `./plugins/canvas`. There is no per-file ignore for plugin installs. Install id `canvas@uia-canvas-claude`. Repo renamed canvas-mcp → canvas-claude-skill → uia-canvas-claude → uia-canvas-mcp on 2026-12-02 (marketplace name stays `uia-canvas-claude`); login data stays in `~/.local/share/canvas-mcp` on purpose (renaming it forces a new login). (2026-12-01)
- Tool full name `mcp__plugin_canvas_canvas__canvas_get` (plugin_<plugin>_<server>); SKILL.md `allowed-tools` uses it. Renaming plugin or server breaks that line. (2026-12-01)
- Check: `claude plugin validate plugins/canvas` and `claude plugin validate .claude-plugin/marketplace.json`; smoke-test load with `claude -p --plugin-dir <repo>/plugins/canvas "<list canvas tools>"`. (2026-12-01)
- MCP server startup limit is 30 s (MCP_TIMEOUT); the browser login must stay inside the tool call, never at startup. Tool timeout ~28 h, stdio idle 30 min. (2026-12-01)
- Bump `version` in plugins/canvas/.claude-plugin/plugin.json on each release, or installed users stay on the old one. (2026-12-01)
- SKILL.md `allowed-tools` lists every tool by full name; add the new name there when adding a tool to TOOLS in canvas_mcp.py. (2026-12-02)
- Re-survey Canvas with a scratch script that imports canvas_mcp and calls `_get` (no login window); the page files' numbers come from a 41-course survey on 2026-12-02. (2026-12-02)
- Other agents: `plugins/canvas/pyproject.toml` packages the same script as `uia-canvas-mcp` (hatchling, single module) for `uvx --from git+...#subdirectory=plugins/canvas`; `skills.sh.json` points `npx skills` at the skill. Bump both version fields together. (2026-12-02)
