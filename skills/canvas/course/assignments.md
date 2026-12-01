# Assignments (Oppgaver)

Canvas page: `/courses/<id>/assignments` · Read with: `canvas_assignments`, `canvas_submission`
In 37 of 41 courses (0 to 29 per course, 282 in total). Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Every graded or ungraded task: compulsory assignments (obliger), hand-ins, project deliverables,
digital tests, quizzes, group sign-ups. For each, the user's own submission and result.

## How to read it
- `canvas_assignments(course=None, status="all")` — one line per assignment with due date, points,
  submission type, status, submitted time, score, grade, late/missing.
  status: `upcoming`, `missing`, `unsubmitted`, `submitted` (waiting for grading), `graded`.
- `canvas_submission(course, assignment)` — the assignment in full (description, rubric, attempts
  allowed) and the delivery: files handed in (with file_id), text, every attempt, score, grade,
  **teacher comments** and **rubric marks**. Use it for "what feedback did I get on X".
- Assignment groups and their weights: `canvas_get courses/<id>/assignment_groups`.

## Submission types seen
| submission_types | Count | Meaning |
| --- | --- | --- |
| online_upload | 110 (+33 with text entry) | file hand-in |
| none | 40 | nothing to hand in in Canvas (oral, on paper, info only) |
| external_tool | 37 | handed in elsewhere: `matric.uia.no` digital tests (30, maths courses), New Quizzes `quiz-lti` (6), Roll Call attendance (1) |
| online_quiz | 24 | classic quiz, see quizzes.md |
| not_graded | 16 | no grade |
| online_text_entry | 10 | text typed into Canvas |

## Notes
- Submission `workflow_state`: unsubmitted, submitted, pending_review, graded. `grade` is text
  ("100%", "complete", "B"); `score` is points.
- `grading_type: pass_fail` gives grade "complete"/"incomplete".
- Your submitted files are also kept in your personal files, folder "Innleveringer" (global/account-files.md).
- External-tool assignments (digital tests) only show the score Canvas received, not the questions.
