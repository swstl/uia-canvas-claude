# IgniteAI Søk

Canvas page: course menu "IgniteAI Søk"
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Instructure's AI search over the course. If courses/:course_id/tabs lists it as internal, try courses/:course_id/smartsearch?q=<text>. It is an external tool (LTI): the content lives in another service, and the Canvas REST API cannot read it. `courses/:course_id/tabs` gives the tab's html_url; give that link to the user.

## Notes
<!-- Fill in after testing. -->
