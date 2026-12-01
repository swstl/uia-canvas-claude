# Inbox (Innboks)

Canvas page: `/conversations`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Canvas messages between you, teachers and other students.

## How to fetch it
- `conversations?scope=inbox`: conversation list (subject, last_message, participants). Other scopes: unread, starred, sent, archived.
- `conversations/:id?auto_mark_as_read=false`: every message in one conversation. Without `auto_mark_as_read=false`, reading marks it as read for the user.
- `conversations/unread_count`

## Notes
<!-- Fill in after testing. -->
