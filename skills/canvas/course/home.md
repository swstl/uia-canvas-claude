# Home (Hjem)

Canvas page: `/courses/:course_id`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Whatever the teacher picked as the course front page.

## How to fetch it
- `courses/:course_id`: read `default_view` first.
  - `wiki`: `courses/:course_id/front_page` (title, body as HTML).
  - `modules`: see modules.md.
  - `syllabus`: `courses/:course_id?include[]=syllabus_body`.
  - `assignments`: see assignments.md. `feed`: recent activity, see announcements.md.

## Notes
<!-- Fill in after testing. -->
