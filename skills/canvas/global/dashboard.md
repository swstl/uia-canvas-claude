# Dashboard (Dashbord)

Canvas page: `/`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Course cards for the current term, the to-do list, recent activity and what is due.

## How to fetch it
- `dashboard/dashboard_cards`: the course cards (id, shortName, courseCode, term).
- `users/self/todo`: assignments waiting for a submission.
- `users/self/missing_submissions?include[]=course`: overdue work.
- `users/self/upcoming_events`: next calendar events and due dates.
- `planner/items?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD`: the planner list (assignments, announcements, discussions per day).
- `users/self/activity_stream`: recent announcements, discussion replies, messages and grades across all courses.

## Notes
<!-- Fill in after testing. -->
