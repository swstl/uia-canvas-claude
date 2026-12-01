# Account (Konto)

Canvas page: `/profile` and the Account menu · Read with: `canvas_get`
Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## Subpages (Account menu)
| Menu item | Page | API |
| --- | --- | --- |
| Varsler (Notifications) | `/profile/communication` | `users/self/communication_channels` (email, push); per-channel `.../<id>/notification_preferences` |
| Profil | `/profile` | `users/self/profile`: name, primary_email, login_id, time_zone, `calendar.ics` feed URL |
| Filer (Files) | `/files` | see account-files.md |
| Innstillinger (Settings) | `/profile/settings` | `users/self/settings` (UI preferences), `users/self` |
| ePortefølje | `/dashboard/eportfolios` | `users/self/eportfolios` (empty) |
| Timeplan, Course Evaluations, Portfolio | external tools in the Account menu | not readable; see course/external/ |
| QR for mobile login, Log out | | none |

## Notes
- `users/self` gives the user id, needed where "self" is not accepted (e.g. `outcome_results`).
- `users/self/page_views` is 403 for students.
- Never show the user's email/login details unless they ask.
