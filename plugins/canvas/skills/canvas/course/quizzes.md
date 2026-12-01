# Quizzes (Quizer)

Canvas page: `/courses/<id>/quizzes` · Read with: `canvas_get`
Tab in 7 of 41 courses (0 to 9 classic quizzes). Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Classic Canvas quizzes: graded quizzes (`quiz_type: assignment`), practice quizzes and surveys.

## How to read it
- List: `canvas_get courses/<id>/quizzes fields=["id","title","quiz_type","due_at","points_possible","allowed_attempts"]`
- Your attempts and scores: `canvas_get courses/<id>/quizzes/<quiz_id>/submissions` → `quiz_submissions[]`
  with attempt, score, kept_score (the one that counts), workflow_state.
- Graded quizzes are also assignments (`online_quiz`), so `canvas_assignments` shows their score.

## Notes
- When the tab is hidden the endpoint answers 404 "Den siden er deaktivert for dette emnet".
- New Quizzes are not here: they are assignments with an external tool (`quiz-lti`); only their score
  shows, through `canvas_assignments`.
