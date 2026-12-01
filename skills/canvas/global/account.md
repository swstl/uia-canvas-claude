# Account (Konto)

Canvas page: `/profile`, `/profile/settings`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Your own profile: name, email, time zone, personal files, notification channels.

## How to fetch it
- `users/self`: id, name, short_name, locale. The id is what other endpoints call "self".
- `users/self/profile`: primary_email, login_id, time_zone, calendar.ics (personal calendar feed URL).
- `users/self/files`: personal files (not course files).

## Notes
<!-- Fill in after testing. -->
