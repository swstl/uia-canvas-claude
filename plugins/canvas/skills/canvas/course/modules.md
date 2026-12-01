# Modules (Moduler)

Canvas page: `/courses/<id>/modules` · Read with: `canvas_modules`
In 37 of 41 courses (up to 18 modules, 236 in total). Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
The course content, week by week or by topic: lecture slides, notes, exercise sets and solutions,
recordings, readings, links, and links to assignments and quizzes. Most UiA courses hide the Files
page, so **modules are the main way to reach course files.**

Item types across all courses: File 906, ExternalUrl 249, Page 241, Assignment 70, SubHeader 65,
Quiz 19, Discussion 3, ExternalTool 3.

## How to read it
`canvas_modules(course, module=None)` returns each module with its items and what to call next:

| Item type | What it is | Next step |
| --- | --- | --- |
| File | slides, PDFs, notebooks, zip files | `canvas_download(file_id)`, then Read the file |
| Page | a wiki page (text, often with links/embedded files) | `canvas_get(get, text=true)` |
| ExternalUrl | a link, very often a Panopto recording (`uia.cloud.panopto.eu`), sometimes YouTube or a paper | give the link to the user |
| ExternalTool | an LTI launch, e.g. a Panopto recording | link only |
| Assignment | an assignment | `canvas_submission(course, id)` |
| Quiz | a classic quiz | `canvas_get(get, text=true)`; results: see quizzes.md |
| Discussion | a discussion topic | `canvas_get(get)` and `<get>/view` |
| SubHeader | a heading inside a module | none |

## Notes
- File ids from modules work with `files/<id>` even when the Files tab is hidden. Files that are not
  linked from a module, page or announcement cannot be listed by students (see files.md).
- Pages linked from modules can be read even when the Pages tab is hidden.
- Typical module names: "Course Information", "Lectures", "Exercises", "Week 1"...; filter with
  `module="lecture"`.
- A course with no modules returns a note; look at Home (syllabus) instead.
- `unlock_at` on a module means its content opens later.
