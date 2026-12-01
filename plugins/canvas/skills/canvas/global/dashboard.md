# Dashboard (Dashbord)

Canvas page: `/` · Read with: `canvas_upcoming`, `canvas_announcements`
Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Course cards for favourite courses, the to-do list, recent activity, and the planner (what is due when).

## How to read it
- "What's due / what do I have to do": `canvas_upcoming(days=14)` — planner items (assignments,
  quizzes, discussions, events) with submitted/graded/missing flags, plus missing work this semester.
- Recent teacher messages: `canvas_announcements`.
- Cards: `canvas_get dashboard/dashboard_cards fields=["id","courseCode","longName","isFavorited"]`
  (the courses marked as favourites).
- Activity feed: `canvas_get users/self/activity_stream` (types seen: Announcement, Submission,
  Message, Conversation); unread counts: `users/self/activity_stream/summary`.

## Notes
- `users/self/todo` and `users/self/upcoming_events` were empty; the planner endpoint
  (`planner/items`) is the reliable one.
- `users/self/missing_submissions` includes very old courses (2024); `canvas_upcoming` keeps only
  this semester's.
