# Plugin packaging

- Repo root is both plugin (`.claude-plugin/plugin.json`, name `canvas`) and marketplace (`marketplace.json`, name `canvas-mcp`, source `./`). Install id `canvas@canvas-mcp`. (2026-12-01)
- Tool full name `mcp__plugin_canvas_canvas__canvas_get` (plugin_<plugin>_<server>); SKILL.md `allowed-tools` uses it. Renaming plugin or server breaks that line. (2026-12-01)
- Check: `claude plugin validate .` and `claude plugin validate .claude-plugin/marketplace.json`; smoke-test load with `claude -p --plugin-dir <repo> "<list canvas tools>"`. (2026-12-01)
- MCP server startup limit is 30 s (MCP_TIMEOUT); the browser login must stay inside the tool call, never at startup. Tool timeout ~28 h, stdio idle 30 min. (2026-12-01)
- Bump `version` in plugin.json on each release, or installed users stay on the old one. (2026-12-01)
