# Syllabus (Emneoversikt)

Canvas page: `/courses/<id>/assignments/syllabus` · Read with: `canvas_course` (home) or `canvas_get`
Tab in 14 of 41 courses; it is also the Home page in 22. Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
The course description written by the teacher: learning goals, weekly plan, literature, exam form
and dates, compulsory work, contact info, followed by an automatic list of all assignments and
events with dates.

## How to read it
`canvas_get courses/<id> params={"include[]": ["syllabus_body"]} fields=["syllabus_body"] text=true`
The assignment list part comes from `canvas_assignments`.
