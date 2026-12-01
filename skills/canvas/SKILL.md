---
name: canvas
description: Use when the user asks about anything on Canvas (UiA's learning platform, uia.instructure.com) - their courses, assignments, deadlines, announcements, modules, lecture material, discussions, grades, classmates and teachers, calendar or inbox messages - or pastes a Canvas link.
allowed-tools: mcp__plugin_canvas_canvas__canvas_get
---

# Canvas

Read the user's Canvas through one MCP tool, `canvas_get` (full name
`mcp__plugin_canvas_canvas__canvas_get`). It does a GET on the Canvas REST API as the user and
returns JSON. It cannot post, submit or change anything.

## Calling it

- `path`: an API path (`courses`, `/api/v1/courses/123/assignments`) or a Canvas page URL from the
  browser (`https://uia.instructure.com/courses/123/discussion_topics/456`), which maps onto the
  matching API path.
- `params`: query parameters, e.g. `{"per_page": 100, "include[]": ["submission"]}`.
- `all_pages`: true joins every page of a list. Use it with `per_page: 100` for full lists.
- `fields`: keep only these keys of each object, e.g. `["id", "name", "due_at"]`. Use it on every
  list call: full objects are large, and long lists overflow the tool result.
- Text fields such as `message`, `description` and `body` are HTML. Summarise them; do not dump raw HTML.

## Login

The first call, and the first call after the session expires, may open a browser window where the
user logs in (Feide, then Microsoft with MFA). The call waits up to 5 minutes. If a call is slow,
tell the user to look for that window. If it fails with a login error, ask them to try again.

## Finding your way

Canvas pages map onto the files below. Open only the file for the page you need.

1. Get the course id from [global/courses.md](global/courses.md) (or from a pasted URL).
2. `courses/<id>/tabs` lists the menu that course really has, in order. Tabs with type `external`
   are LTI tools whose content is outside Canvas.
3. Open the file for that page and use the endpoints it lists.

Global menu (left dark bar):

| Menu          | File |
| ------------- | ---- |
| Konto         | [global/account.md](global/account.md) |
| Dashbord      | [global/dashboard.md](global/dashboard.md): to-do, missing work, planner, recent activity |
| Emner         | [global/courses.md](global/courses.md): course ids, course menus |
| Grupper       | [global/groups.md](global/groups.md) |
| Kalender      | [global/calendar.md](global/calendar.md) |
| Innboks       | [global/inbox.md](global/inbox.md) |
| Historikk     | [global/history.md](global/history.md) |
| Søk           | [global/search.md](global/search.md) |
| Commons       | [global/commons.md](global/commons.md) |

Course menu (inside a course):

| Menu                  | File |
| --------------------- | ---- |
| Hjem                  | [course/home.md](course/home.md) |
| Kunngjøringer         | [course/announcements.md](course/announcements.md) |
| Moduler               | [course/modules.md](course/modules.md): lecture material, pages, files |
| Oppgaver              | [course/assignments.md](course/assignments.md) |
| Personer              | [course/people.md](course/people.md) |
| Diskusjoner           | [course/discussions.md](course/discussions.md) |
| Vurderinger           | [course/grades.md](course/grades.md) |
| Notatbok              | [course/notebook.md](course/notebook.md) |
| Library subject guide | [course/external/library-subject-guide.md](course/external/library-subject-guide.md) |
| Timeplan              | [course/external/timetable.md](course/external/timetable.md) |
| Panopto Video         | [course/external/panopto.md](course/external/panopto.md) |
| IgniteAI Søk          | [course/external/ignite-ai-search.md](course/external/ignite-ai-search.md) |
| Google Drive          | [course/external/google-drive.md](course/external/google-drive.md) |
| Pensumliste           | [course/external/reading-list.md](course/external/reading-list.md) |
| Zoom                  | [course/external/zoom.md](course/external/zoom.md) |

Every page file is a draft. When an endpoint behaves differently from what its file says, tell the
user so the file can be corrected.
