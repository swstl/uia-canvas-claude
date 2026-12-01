# Pages (Sider)

Canvas page: `/courses/<id>/pages` · Read with: `canvas_get`
Tab in 2 of 41 courses, but pages are used in many more (241 Page items in modules). Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

## What is here
Wiki pages written in Canvas: lecture notes, instructions, weekly plans, link collections, the front page.

## How to read it
- One page: `canvas_get courses/<id>/pages/<url_slug> text=true` (the module item's `get` URL works directly).
- List (only where the tab is on): `canvas_get courses/<id>/pages fields=["title","url","updated_at"]`.

## Notes
- With the tab hidden the list answers 404 "page disabled", but single pages linked from modules open fine.
- Bodies are HTML; `text=true` keeps links as "text (url)", which is where embedded files and
  recordings hide.
