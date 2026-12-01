# My files (Konto → Filer)

Canvas page: `/files` (user files) · Read with: `canvas_get`, `canvas_download`
Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
The user's personal Canvas storage, in these folders:
- **Innleveringer** (Submissions): a copy of every file the user has handed in, one subfolder per
  course. Use it to find "the report I submitted in IKT999".
- **conversation attachments**: files sent in Inbox messages.
- **my files**, **unfiled**: personal uploads.
- **profile pictures**.

## How to read it
- Folders: `canvas_get users/self/folders all_pages=true fields=["id","full_name","files_count"]`
- Files in a folder: `canvas_get folders/<folder_id>/files fields=["id","display_name","size","updated_at"]`
- All files: `canvas_get users/self/files all_pages=true fields=["id","display_name","folder_id"]`
- Download: `canvas_download(file_id)`. Submitted files also show in `canvas_submission` with file ids.
