# Inbox (Innboks)

Canvas page: `/conversations` · Read with: `canvas_inbox`
Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Canvas messages: from teachers to a class or a student, group messages, system messages such as
course evaluation reminders, and replies to submission comments.

## How to read it
- `canvas_inbox()` — conversations newest first (subject, course, unread, participants, last message).
  `scope`: inbox, unread, starred, sent, archived.
- `canvas_inbox(conversation=<id>)` — every message, with attachments (file_id → `canvas_download`).
- Unread count: `canvas_get conversations/unread_count`.

## Notes
- `canvas_inbox` reads with `auto_mark_as_read=false`, so it never marks messages as read.
