# uia-canvas-mcp

Canvas LMS for AI agents, built for UiA (`uia.instructure.com`): an MCP server with 13 Canvas tools and a
skill that maps every Canvas page. It works as a Claude Code plugin and with any MCP client (Codex,
Cursor, Gemini CLI, Claude Desktop, VS Code, ...). It needs no API token: it logs in through a real
browser window (Feide, then Microsoft) and uses the session cookies with the Canvas REST API, because UiA
students can't create their own access tokens.

## Install

Pick the section for the app you use. `/plugin` only exists in Claude Code (the terminal app), not in a
Claude Desktop chat. Claude on the web (claude.ai) can't run this server at all: the login needs a
browser on your own computer.

Any browser works. The login uses Chrome, Edge, Brave or Chromium when one is installed, and otherwise
downloads Playwright's own Chromium once (about 150 MB). The login window has its own profile, so it
doesn't touch your normal browser. Firefox and Safari can't be automated, so they are not used.

### Claude Desktop (Windows, macOS)

Download [uia-canvas.mcpb](https://github.com/swstl/uia-canvas-mcp/releases/latest/download/uia-canvas.mcpb)
and double-click it, or drag it into the Claude Desktop window (or Settings > Extensions > Advanced
settings > Install Extension). Claude Desktop installs Python and the dependencies itself; you need
nothing else. Then ask about Canvas in any chat. To update, install the newest `.mcpb` the same way.

### Claude Code

Needs [uv](https://docs.astral.sh/uv/getting-started/installation/) (Windows:
`winget install --id=astral-sh.uv -e`, then restart the terminal).


```
/plugin install canvas --marketplace swstl/uia-canvas-mcp
```

or in two steps: `/plugin marketplace add swstl/uia-canvas-mcp`, then `/plugin install canvas@uia-canvas-claude`.
The install copies only `plugins/canvas/`. To keep the rest of the repo (notes, hooks) out of the
marketplace's own checkout as well, add it from a shell with
`claude plugin marketplace add swstl/uia-canvas-mcp --sparse .claude-plugin plugins`.
Update with `/plugin marketplace update uia-canvas-claude`, `/plugin update canvas@uia-canvas-claude`, then
`/reload-plugins`.

### Other AI tools

The server is a Python package that any MCP client can start with `uvx` (uv's `npx`). It needs
[uv](https://docs.astral.sh/uv/getting-started/installation/) and git. Without git, use
`https://github.com/swstl/uia-canvas-mcp/archive/refs/heads/main.zip#subdirectory=plugins/canvas` in place
of the `git+...` value below. Log in once first; this also downloads the dependencies, so the first start
in your AI tool is quick:

```bash
uvx --from "git+https://github.com/swstl/uia-canvas-mcp#subdirectory=plugins/canvas" uia-canvas-mcp login
```

**Codex**

```bash
codex mcp add canvas -- uvx --from "git+https://github.com/swstl/uia-canvas-mcp#subdirectory=plugins/canvas" uia-canvas-mcp serve
```

Then raise the timeouts under the `[mcp_servers.canvas]` table that command adds to `~/.codex/config.toml`.
Codex stops a tool after 60 seconds by default, and a call may wait for you to log in:

```toml
startup_timeout_sec = 60
tool_timeout_sec = 600
```

**Cursor (`~/.cursor/mcp.json`), Gemini CLI (`~/.gemini/settings.json`), Windsurf and
most others**

```json
{
  "mcpServers": {
    "canvas": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/swstl/uia-canvas-mcp#subdirectory=plugins/canvas", "uia-canvas-mcp", "serve"]
    }
  }
}
```

**VS Code** (`.vscode/mcp.json`): the same, under `"servers"` with `"type": "stdio"` added.

**The skill** (the page map that tells the agent where things are in Canvas), for agents that support
Agent Skills (Codex, Cursor, Claude Code, ...):

```bash
npx skills add swstl/uia-canvas-mcp
```

or copy `plugins/canvas/skills/canvas/` into your agent's skills folder (Codex: `~/.codex/skills/canvas`).
The tools work without the skill too; their descriptions cover the basics.

## Use

Ask your agent about Canvas: "what's due this week?", "what feedback did I get on assignment 3 in IKT999?",
"summarise the latest announcements in IKT999", "download the lecture slides about transformers",
"read this discussion: <link>".

Tools: `canvas_courses`, `canvas_course` (overview of one course), `canvas_upcoming`, `canvas_announcements`,
`canvas_modules`, `canvas_assignments`, `canvas_submission` (your delivery, comments, rubric),
`canvas_grades`, `canvas_search`, `canvas_download`, `canvas_inbox`, `canvas_get` (any endpoint) and
`canvas_login`. The `canvas` skill tells Claude which Canvas page holds what and which tool reads it.

The first time, and whenever the session expires, a browser window opens. The script clicks through
Feide for you. You type your Microsoft login and approve MFA. Pick **Yes** on "Stay signed in?":
Microsoft then remembers the browser profile, and later re-logins happen in the background without a
window.

The first start downloads the Python dependencies (about 50 MB). If Claude Code reports that the
`canvas` server failed to start, run `uv run plugins/canvas/canvas_mcp.py check` once and restart Claude Code.

## Plugin layout

```
.claude-plugin/marketplace.json   this repo is its own Claude Code marketplace; it lists plugins/canvas
skills.sh.json                    tells `npx skills` where the skill is
plugins/canvas/                   the plugin: the only folder an install copies
  .claude-plugin/plugin.json      Claude Code plugin manifest
  .mcp.json                       starts canvas_mcp.py as the `canvas` MCP server (Claude Code)
  manifest.json, .mcpbignore      the Claude Desktop bundle (uia-canvas.mcpb)
  pyproject.toml                  the `uia-canvas-mcp` Python package (uvx, any MCP client)
  canvas_mcp.py                   login, API client, the 13 MCP tools, CLI (one uv script)
  skills/canvas/SKILL.md          entry point: tool table, "where to look" guide, page map
  skills/canvas/global/*.md       one file per global menu page (Konto, Dashbord, Emner, Kalender, ...)
  skills/canvas/course/*.md       one file per Canvas course page (Hjem, Moduler, Oppgaver, ...)
  skills/canvas/course/external/  course menu tabs that are external (LTI) tools (Panopto, Timeplan, ...)
.github/workflows/release.yml     a `v*` tag builds uia-canvas.mcpb and attaches it to a GitHub release
.githooks/                        credential scan on commit and push (not installed)
.claude/                          project notes and an optional push-on-stop hook (not installed)
```

Each page file says what that Canvas page holds, which tool reads it, and what is special about it at
UiA. The numbers in them come from a survey of 41 UiA courses (2023-2026) on 2026-12-02. When a page
behaves differently, correct its file.

## Command line

The same script works without Claude (from the repo root):

```bash
cd plugins/canvas
uv run canvas_mcp.py login                       # log in, save cookies
uv run canvas_mcp.py get courses                 # API path; /api/v1 is optional
uv run canvas_mcp.py get courses/<course_id>/assignments --all
uv run canvas_mcp.py get https://uia.instructure.com/courses/<course_id>/discussion_topics/<topic_id>/view
uv run canvas_mcp.py tool canvas_upcoming '{"days": 7}'   # any MCP tool
uv run canvas_mcp.py check                       # offline self-check
```

## Settings

| Variable           | Default                       |
| ------------------ | ----------------------------- |
| `CANVAS_URL`       | `https://uia.instructure.com` |
| `CANVAS_FEIDE_ORG` | `uia.no`                      |
| `CANVAS_BROWSER`   | first of brave, google-chrome-stable, google-chrome, chromium on PATH, then Chrome, Edge, Playwright's Chromium |

## Security

`~/.local/share/canvas-mcp/` holds the session cookies (`cookies.json`, mode 600) and the browser
profile. Both give full access to your Canvas account, like a password. Never commit or share them.
Requests only go to `CANVAS_URL`. The client refuses other hosts and does not follow redirects, so the
cookie can't leak elsewhere. File downloads follow Canvas's redirect to Instructure's file store
without the cookie.

The tools only read (GET): they cannot post, submit or change anything in Canvas. The one exception
on your own machine is `canvas_download`, which saves files to `~/Downloads/canvas/` (or the folder
you give it).

## Working on this repo

```bash
git config core.hooksPath .githooks   # once per clone: turns on the credential scan
python3 .githooks/check_secrets.py    # scan every tracked file by hand
```

The hooks block commits and pushes that contain session cookies, cookie files, tokens or keys. Mark a
false positive with `secret-scan: allow` on that line; never use `--no-verify`. Bump `version` in
`plugins/canvas/.claude-plugin/plugin.json`, `plugins/canvas/pyproject.toml` and
`plugins/canvas/manifest.json` when installed copies should update (`canvas_mcp.py check` fails when they
differ), then push a tag such as `v0.5.0` to publish the Claude Desktop bundle.
Dependencies are listed twice (pyproject and the script header); `canvas_mcp.py check`
fails when they differ. Check the manifests with
`claude plugin validate plugins/canvas` and `claude plugin validate .claude-plugin/marketplace.json`.
