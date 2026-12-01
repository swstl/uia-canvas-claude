# People (Personer)

Canvas page: `/courses/<id>/users` · Read with: `canvas_get`
Tab in 32 of 41 courses (24 to 780 people). Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Teachers, teaching assistants and students in the course, its sections, and its groups (project
groups, lab groups).

## How to read it
- Teachers only: `canvas_get courses/<id>/users params={"enrollment_type[]": ["teacher", "ta"]} fields=["id","name"]`
- Everyone (big): add `all_pages=true` and `fields=["id","name"]`; search: `params={"search_term": "name"}`.
- Sections: `courses/<id>/sections`. Groups: `courses/<id>/groups` (up to 304 in one course) and
  your own groups: `users/self/groups` (global/groups.md).

## Notes
- When the People tab is hidden, `users` and `groups` return 403 (8 courses); `sections` still works.
- Use `fields`: user objects are small but lists are long.
