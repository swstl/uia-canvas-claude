# Courses (Emner)

Canvas page: `/courses`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Every course you are enrolled in. Start here to get a course id, which every page under `course/` needs.

## How to fetch it
- `courses?enrollment_state=active&include[]=term&per_page=100`: current courses. name looks like "IKT999-1 26H Example course", course_code like "IKT999-1 26H", term.name like "2026 HØST".
- `courses?include[]=term&per_page=100` with all_pages: past courses too.
- `courses/:course_id`: one course. `default_view` says what its Home page shows.
- `courses/:course_id/tabs`: the course's own left menu, in order. Each tab has label, type (`internal` or `external` = LTI tool), html_url and hidden. Use it to see which pages a course has before opening a file under `course/`.

## Notes
<!-- Fill in after testing. -->
