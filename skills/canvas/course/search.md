# IgniteAI Search (IgniteAI Søk)

Canvas page: `/courses/<id>/search` (internal tab `search`) · Read with: `canvas_search`
In 39 of 41 courses. Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Instructure's meaning-based search inside one course. It finds announcements, assignments, wiki
pages and discussions whose content matches a question, even with different wording.

## How to read it
- `canvas_search` runs it for each course it searches (with the plain title/text search alongside).
- Raw: `canvas_get courses/<id>/smartsearch params={"q": "exam date"}` → `results[]` with
  content_type (Announcement, Assignment, WikiPage, DiscussionTopic), title, body (HTML), html_url,
  relevance (0-100) and distance.

## Notes
- It does not index files or module items: lecture slides are only found by title search
  (`canvas_search` covers that).
- In 17 of 41 courses the response had `status: "index_incomplete"`: results are partial there.
- Results with relevance below about 50 are mostly noise; `canvas_search` drops them.
- Not the same as the external "Søk" tab (see external/smartsearch.md).
