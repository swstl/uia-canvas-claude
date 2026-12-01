---
name: canvas
description: Use when the user asks about anything on Canvas (UiA's learning platform, uia.instructure.com) - their courses, assignments, deadlines, what is due, results and teacher feedback, announcements, lecture slides and course material, modules, discussions, grades, classmates and teachers, groups, calendar, inbox messages or submitted files - or pastes a Canvas link.
allowed-tools: mcp__plugin_canvas_canvas__canvas_courses mcp__plugin_canvas_canvas__canvas_course mcp__plugin_canvas_canvas__canvas_announcements mcp__plugin_canvas_canvas__canvas_modules mcp__plugin_canvas_canvas__canvas_assignments mcp__plugin_canvas_canvas__canvas_submission mcp__plugin_canvas_canvas__canvas_grades mcp__plugin_canvas_canvas__canvas_upcoming mcp__plugin_canvas_canvas__canvas_search mcp__plugin_canvas_canvas__canvas_download mcp__plugin_canvas_canvas__canvas_inbox mcp__plugin_canvas_canvas__canvas_get mcp__plugin_canvas_canvas__canvas_login
---

# Canvas

Read the user's Canvas (UiA) through the `canvas` MCP server's tools (in Claude Code their full names are
`mcp__plugin_canvas_canvas__<tool>`; other agents list them under the server name `canvas`). They read as the user and cannot post, submit or change anything,
except `canvas_download`, which saves a file to disk.

## Tools

| Tool | Use it for |
| --- | --- |
| `canvas_courses(term)` | course ids/codes; `term="current"` (default), `"all"`, `"2026 VÅR"` |
| `canvas_course(course)` | one course: its menu, Home text, grade, latest announcements, open work. **Start here** for a course |
| `canvas_upcoming(days)` | what is due soon across all courses, plus missing work |
| `canvas_announcements(course, days, full_text)` | teachers' messages (changes, exams, deadlines) |
| `canvas_modules(course, module)` | course material week by week; the way to lecture files |
| `canvas_assignments(course, status)` | assignments with your status, score and grade |
| `canvas_submission(course, assignment)` | one assignment in full + your delivery, comments, rubric marks |
| `canvas_grades(course)` | course totals |
| `canvas_search(query, course, all_courses)` | find anything by words or meaning |
| `canvas_download(file, dest_dir)` | save a file (by file_id) to `~/Downloads/canvas/`, then Read it |
| `canvas_inbox(conversation, scope)` | Canvas messages, without marking them read |
| `canvas_get(path, params, all_pages, fields, text)` | any other API endpoint; see the page files |
| `canvas_login()` | force a new login |

- `course` is an id, a Canvas URL or part of the code/name ("IKT999", "databases"). Most tools default
  to this semester's courses when `course` is left out.
- Times are local (Europe/Oslo). HTML comes back as plain text with links as "text (url)".
- With `canvas_get`, always pass `fields` on lists and `text=true` on pages/messages.

## Login

The first call, or the first after the session expires, may open a browser window for the user to
log in (Feide, then Microsoft with MFA). The call waits up to 5 minutes. If a call is slow, tell the
user to look for that window. After a login error, ask them to try again or use `canvas_login`.

## Where things are

| The user asks about | Look in |
| --- | --- |
| deadlines, what to do this week | `canvas_upcoming`, then `canvas_assignments(status="upcoming")` |
| results, feedback, "did I pass X" | `canvas_assignments(status="graded")`, `canvas_submission`, `canvas_grades` |
| what the teacher said about X | `canvas_announcements`, then `canvas_search` |
| lecture slides, notes, exercises | `canvas_modules`, `canvas_download`; no modules → course Home |
| course plan, exam form, literature | `canvas_course` (Home / syllabus), external/reading-list.md |
| lecture times and rooms | not in Canvas: Timeplan (course/external/timetable.md) |
| recordings | Panopto links in `canvas_modules` |
| a file I handed in | `canvas_submission` or global/account-files.md (folder Innleveringer) |
| messages | `canvas_inbox` |
| something, somewhere | `canvas_search` (add `all_courses=true` for old courses) |

## Page files

Each Canvas page has a file with what it holds, how to read it and UiA specifics. Open the one you need.

Global menu (left bar): [Konto](global/account.md) ([Filer](global/account-files.md)) ·
[Dashbord](global/dashboard.md) · [Emner](global/courses.md) · [Grupper](global/groups.md) ·
[Kalender](global/calendar.md) · [Innboks](global/inbox.md) · [Historikk](global/history.md) ·
[Søk](global/search.md) · [Commons](global/commons.md) · [Hjelp](global/help.md)

Course menu, Canvas pages (`canvas_course` shows which ones a course has):

| Menu | File | Menu | File |
| --- | --- | --- | --- |
| Hjem | [course/home.md](course/home.md) | Diskusjoner | [course/discussions.md](course/discussions.md) |
| Kunngjøringer | [course/announcements.md](course/announcements.md) | Quizer | [course/quizzes.md](course/quizzes.md) |
| Moduler | [course/modules.md](course/modules.md) | Filer | [course/files.md](course/files.md) |
| Oppgaver | [course/assignments.md](course/assignments.md) | Sider | [course/pages.md](course/pages.md) |
| Vurderinger | [course/grades.md](course/grades.md) | Emneoversikt | [course/syllabus.md](course/syllabus.md) |
| Personer | [course/people.md](course/people.md) | Samarbeid | [course/collaborations.md](course/collaborations.md) |
| IgniteAI Søk | [course/search.md](course/search.md) | Læringsmål | [course/outcomes.md](course/outcomes.md) |
| Notatbok | [course/notebook.md](course/notebook.md) | Vurderingsveiledninger | [course/rubrics.md](course/rubrics.md) |
| Innstillinger | [course/settings.md](course/settings.md) | Elementbanker | [course/item-banks.md](course/item-banks.md) |

Course menu, external tools (content outside Canvas; only links):
[Course Evaluations](course/external/course-evaluations.md) ·
[Pensumliste](course/external/reading-list.md) · [Zoom](course/external/zoom.md) ·
[Panopto Video](course/external/panopto.md) · [Søk](course/external/smartsearch.md) ·
[Library subject guide](course/external/library-subject-guide.md) ·
[Google Drive](course/external/google-drive.md) · [Timeplan](course/external/timetable.md) ·
[Chat](course/external/chat.md) · [Office 365](course/external/office-365.md) ·
[Ally](course/external/ally.md) · [FeedbackFruits](course/external/feedbackfruits.md) ·
[Smartdesigner](course/external/smartdesigner.md) ·
[Pearson / McGraw-Hill](course/external/publisher-tools.md) ·
[Attendance](course/external/attendance.md) · [SCORM](course/external/scorm.md)

When a page behaves differently from its file, tell the user so the file can be corrected.
