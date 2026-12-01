# Files (Filer)

Canvas page: `/courses/<id>/files` · Read with: `canvas_modules` + `canvas_download`
Tab in only 4 of 41 courses (up to 379 files). Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
The course's file storage: slides, exercises, exams from earlier years, images.

## How to read it
- Where the tab is visible: `canvas_get courses/<id>/files all_pages=true fields=["id","display_name","size","updated_at"]`
  and folders: `courses/<id>/folders`.
- Everywhere else, reach files through what links them: `canvas_modules` (906 file items),
  announcement attachments, assignment descriptions and pages. Then `canvas_download(file_id)`.

## Notes
- With the tab hidden, `courses/<id>/files` and even `folders/<id>/files` return 403, but single
  files by id (`files/<id>`) work when they are linked somewhere.
- `courses/<id>/folders` still lists folder names and file counts when the tab is hidden (names like
  "course files", "Eksamener", "_Forelesninger", "_Øvinger", "Timeplaner eksamen"), so you can tell
  the user that files exist even if you cannot open them.
- Downloads go to `~/Downloads/canvas/` by default.
