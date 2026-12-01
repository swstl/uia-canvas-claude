# Assignments (Oppgaver)

Canvas page: `/courses/:course_id/assignments`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Every assignment: description, due date, points, how to submit, and your own submission status.

## How to fetch it
- `courses/:course_id/assignments?include[]=submission&order_by=due_at&per_page=100`: name, description (HTML), due_at, lock_at, points_possible, submission_types, submission.workflow_state and score.
- Add `bucket=upcoming` (or overdue, past, unsubmitted, undated, future) to filter.
- `courses/:course_id/assignment_groups?include[]=assignments`: assignment groups and their grade weights.
- `courses/:course_id/assignments/:assignment_id/submissions/self?include[]=submission_comments&include[]=rubric_assessment`: your submission, teacher comments and rubric.

## Notes
<!-- Fill in after testing. -->
