# Home (Hjem)

Canvas page: `/courses/<id>` · Read with: `canvas_course` (field `home`)
In every course. Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Whatever the teacher chose as the course start page. `courses/<id>` → `default_view` says which:

| default_view | Seen in | What Home shows | Read with |
| --- | --- | --- | --- |
| `syllabus` | 22 of 41 | the Emneoversikt text (course description, plan, exam info) plus an assignment list | `canvas_course` → home.syllabus, or `canvas_get courses/<id>?include[]=syllabus_body text=true` |
| `wiki` | 11 | a front page (wiki page) | `canvas_get courses/<id>/front_page text=true` |
| `modules` | 6 | the module list | `canvas_modules` |
| `feed` | 2 | recent activity | `canvas_announcements` |

## Notes
- `front_page` returns 404 "No front page has been set" when the course has none (29 of 41).
- Courses without modules (e.g. IKT999-G 26H) keep their whole plan in the syllabus text: reading list, weekly topics, exam form. Check Home first when you look for course facts.
