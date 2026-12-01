# Grades (Vurderinger)

Canvas page: `/courses/<id>/grades` · Read with: `canvas_grades`, `canvas_assignments`, `canvas_submission`
In 37 of 41 courses. Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Your score on every assignment, quiz and test, teacher comments, rubric results, what-if totals, and
the course total if the teacher shows it.

## How to read it
- Course totals: `canvas_grades` → current_score (graded work so far), final_score (missing work
  counted as 0), current_grade/final_grade when the course uses letter grades.
- Per assignment: `canvas_assignments(course, status="graded")`.
- Comments and rubric for one: `canvas_submission(course, assignment)`.
- All your submissions in one list: `canvas_get courses/<id>/students/submissions params={"student_ids[]": "self"}`
  (403 in 3 courses).

## Notes
- Totals are missing when nothing is graded yet or the teacher hides them (`hide_final_grades`).
- Grades that are not released yet (posting policy) show as no score, not as 0.
- The final course grade (A-F) comes from StudentWeb/exam, not Canvas; Canvas only has coursework.
