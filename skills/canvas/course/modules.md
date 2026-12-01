# Modules (Moduler)

Canvas page: `/courses/:course_id/modules`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
The course structure week by week or topic by topic: lecture slides, pages, assignments, links, videos.

## How to fetch it
- `courses/:course_id/modules?include[]=items&per_page=100`: modules with their items. Canvas leaves items out of big modules; then use `courses/:course_id/modules/:module_id/items`.
- Each item has type, title, html_url and, for most types, url (an API URL you can pass straight to canvas_get):
  - `Page`: url gives the page body (HTML).
  - `File`: url gives file metadata (display_name, size, url = download link). This tool does not download files.
  - `Assignment`, `Discussion`, `Quiz`: url gives that object.
  - `ExternalUrl`: external_url is the link. `ExternalTool`: an LTI tool such as Panopto, see course/external/. `SubHeader`: just a heading.

## Notes
<!-- Fill in after testing. -->
