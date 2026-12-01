# Calendar (Kalender)

Canvas page: `/calendar` · Read with: `canvas_upcoming`, `canvas_get calendar_events`
Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Course events and assignment due dates from all courses, plus personal events.

## How to read it
- Due dates soon: `canvas_upcoming`.
- Events in a range: `canvas_get calendar_events params={"context_codes[]": ["course_<id>"], "start_date": "YYYY-MM-DD", "end_date": "YYYY-MM-DD"}`;
  add `"type": "assignment"` for due dates. Without dates it returns only today. Up to 10 context codes per call.

## Notes
- This semester's courses have no lecture events in Canvas: UiA puts lectures in Timeplan (TP),
  see course/external/timetable.md. Courses from 2023 did use Canvas events.
- `users/self/profile` → `calendar.ics` is a feed URL of the whole Canvas calendar.
