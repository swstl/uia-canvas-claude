# Groups (Grupper)

Canvas page: `/groups`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Student groups (project groups, lab groups). A group has its own announcements, discussions, files and members.

## How to fetch it
- `users/self/groups`: your groups (id, name, course_id).
- `groups/:group_id/users`: members.
- `groups/:group_id/discussion_topics`, `groups/:group_id/files`: group content. Same shape as the course versions.

## Notes
<!-- Fill in after testing. -->
