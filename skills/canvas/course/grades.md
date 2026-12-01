# Grades (Vurderinger)

Canvas page: `/courses/:course_id/grades`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Your score on each assignment, teacher comments, and the course total if the teacher shows it.

## How to fetch it
- `courses/:course_id/assignments?include[]=submission&per_page=100`: per assignment: points_possible, submission.score, submission.grade, submission.graded_at.
- `courses/:course_id/enrollments?user_id=self`: grades.current_score, grades.final_score, grades.current_grade.
- Grades the teacher has not released yet (posting policy) are missing or null, not zero.

## Notes
<!-- Fill in after testing. -->
