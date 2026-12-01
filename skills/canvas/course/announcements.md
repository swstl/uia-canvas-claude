# Announcements (Kunngjøringer)

Canvas page: `/courses/<id>/announcements` · Read with: `canvas_announcements`
In every course (1 to 236 per course, 823 in total). Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Teachers' messages to the whole class: room and time changes, cancelled lectures, deadline changes,
exam information, mock exams, Q&A sessions, links to recordings and slides. The most important
place for "did the teacher say anything about X".

## How to read it
- `canvas_announcements` — this semester's courses, newest first, last 60 days. Use `course`,
  `days` (go back further: `days=365`), `full_text=true` for whole messages.
- Attachments come with a `file_id` → `canvas_download`.
- One announcement in full: `canvas_get courses/<id>/discussion_topics/<id> text=true`.
- Replies (if the teacher allowed them): `canvas_get courses/<id>/discussion_topics/<id>/view text=true`.

## Notes
- The raw `announcements` endpoint only covers the last 14 days unless you pass `start_date`;
  `canvas_announcements` handles that.
- `courses/<id>/discussion_topics?only_announcements=true` lists all of a course's announcements at once.
- `unread: true` marks announcements the user has not opened.
- Announcements are also covered by `canvas_search` (text and smart search).
