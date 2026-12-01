# Discussions (Diskusjoner)

Canvas page: `/courses/<id>/discussion_topics` · Read with: `canvas_get`, `canvas_search`
Tab in 8 of 41 courses (0 to 4 topics). Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Discussion threads: Q&A forums, general discussion, weekly discussion tasks (sometimes graded).

## How to read it
- List: `canvas_get courses/<id>/discussion_topics fields=["id","title","posted_at","discussion_subentry_count"]`
- Opening post: `canvas_get courses/<id>/discussion_topics/<topic_id> text=true`
- Whole thread with replies: `canvas_get courses/<id>/discussion_topics/<topic_id>/view text=true`
  (`view[]` with message, user_id, replies[]; `participants` maps user_id to name).

## Notes
- The endpoint answers even when the tab is hidden (mostly empty lists), 403 in 2 courses.
- Topics set to "post before seeing replies" refuse `/view` until the user has posted.
- Announcements are discussion topics too, but this list leaves them out.
