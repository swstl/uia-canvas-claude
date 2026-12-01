# uia-canvas-claude

Claude Code plugin for Canvas LMS (built for UiA, `uia.instructure.com`). It needs no API token: it logs
in through a real browser window (Feide, then Microsoft) and uses the session cookies with the Canvas
REST API. It was made for schools where students can't create their own access tokens.

## Install

Needs [uv](https://docs.astral.sh/uv/) and a Chromium-based browser (Brave, Chrome or Chromium). If you
have none of these, run `uv run --with playwright playwright install chromium` once.

In Claude Code:

```
/plugin install canvas --marketplace swstl/uia-canvas-claude
```

or in two steps: `/plugin marketplace add swstl/uia-canvas-claude`, then `/plugin install canvas@uia-canvas-claude`.
The install copies only `plugins/canvas/`. To keep the rest of the repo (notes, hooks) out of the
marketplace's own checkout as well, add it from a shell with
`claude plugin marketplace add swstl/uia-canvas-claude --sparse .claude-plugin plugins`.
Update with `/plugin marketplace update uia-canvas-claude`, `/plugin update canvas@uia-canvas-claude`, then
`/reload-plugins`.

## Use

Ask Claude about Canvas: "what's due this week?", "what feedback did I get on assignment 3 in IKT999?",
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
.claude-plugin/marketplace.json   this repo is its own marketplace; it lists plugins/canvas
plugins/canvas/                   the plugin: the only folder an install copies
  .claude-plugin/plugin.json      plugin manifest
  .mcp.json                       starts canvas_mcp.py as the `canvas` MCP server
  canvas_mcp.py                   login, API client, the 13 MCP tools, CLI (one uv script)
  skills/canvas/SKILL.md          entry point: tool table, "where to look" guide, page map
  skills/canvas/global/*.md       one file per global menu page (Konto, Dashbord, Emner, Kalender, ...)
  skills/canvas/course/*.md       one file per Canvas course page (Hjem, Moduler, Oppgaver, ...)
  skills/canvas/course/external/  course menu tabs that are external (LTI) tools (Panopto, Timeplan, ...)
.githooks/                        credential scan on commit and push (not installed)
.claude/                          project notes and push-on-stop hook for working on this repo (not installed)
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
| `CANVAS_BROWSER`   | first of brave, google-chrome-stable, google-chrome, chromium |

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
`plugins/canvas/.claude-plugin/plugin.json` when installed copies should update. Check the manifests with
`claude plugin validate plugins/canvas` and `claude plugin validate .claude-plugin/marketplace.json`.
