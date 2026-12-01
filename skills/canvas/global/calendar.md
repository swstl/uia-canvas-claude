# Calendar (Kalender)

Canvas page: `/calendar`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Events and assignment due dates from all courses, plus personal events.

## How to fetch it
- `calendar_events?context_codes[]=course_<id>&start_date=YYYY-MM-DD&end_date=YYYY-MM-DD`: events. Add `type=assignment` for due dates instead. Repeat `context_codes[]` for several courses. Without start/end dates it returns only today.
- `users/self/upcoming_events`: the next few events across everything.

## Notes
<!-- Fill in after testing. -->
