# Groups (Grupper)

Canvas page: `/groups` · Read with: `canvas_get`
Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Every group the user is in: project groups, lab groups, assignment groups, seminar groups (39, all
belonging to courses). A group is a small course space with its own menu: Home, Announcements,
Pages, People, Discussions, Files, Collaborations.

## How to read it
- `canvas_get users/self/groups fields=["id","name","course_id","members_count"]`
- Inside a group: `groups/<id>/tabs`, `groups/<id>/users`, `groups/<id>/discussion_topics`,
  `groups/<id>/files`, `groups/<id>/pages`, announcements via `groups/<id>/discussion_topics?only_announcements=true`.

## Notes
- Group names are set by teachers or students and say little ("5th Assignment Group 11"); use
  `course_id` to see which course a group belongs to.
