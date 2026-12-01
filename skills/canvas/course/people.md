# People (Personer)

Canvas page: `/courses/:course_id/users`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Teachers, teaching assistants and students in the course, and the course's sections and groups.

## How to fetch it
- `courses/:course_id/users?include[]=enrollments&per_page=100`: everyone. Add `enrollment_type[]=teacher` (or ta, student) to filter, `search_term=<name>` to search.
- `courses/:course_id/sections`, `courses/:course_id/groups`

## Notes
<!-- Fill in after testing. -->
