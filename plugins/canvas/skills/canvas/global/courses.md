# Courses (Emner)

Canvas page: `/courses` · Read with: `canvas_courses`, `canvas_course`
Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Every course the user has, current and past, plus a few non-course spaces.

## How to read it
- `canvas_courses()` — this semester; `term="all"` for everything; `term="2026 VÅR"` for one term.
- `canvas_course(course)` — one course's overview: menu (which pages it has and which tool reads
  each), Home content, total grade, latest announcements, open assignments. Start here.
- Every tool that takes `course` accepts the id, a Canvas URL, or part of the code or name
  ("IKT999", "databases"); the newest matching course wins.

## Notes
- Term names look like "2026 HØST" / "2026 VÅR"; course codes end in the term ("IKT999-G 26H").
  "Current" = the newest term that has started (Jan-Jun VÅR, Jul-Dec HØST). Terms have no dates in
  the API, so this is worked out from the name.
- `courses?enrollment_state=active` returns 35 courses back to 2023 (UiA keeps enrollments active);
  without the filter there are 41 (some finished courses only show then). `canvas_courses` uses all.
- Non-course entries: programme spaces, department spaces and programme-start courses
  (term "Standardsemester"), mentor/HMS courses.
- Course menus differ a lot: see each tab's file under course/. `canvas_get courses/<id>/tabs` gives
  the raw menu.
