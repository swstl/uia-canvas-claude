# Zoom

Canvas page: course menu "Zoom"
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Zoom meetings and recordings for the course. Meeting links also show up in announcements and calendar events. It is an external tool (LTI): the content lives in another service, and the Canvas REST API cannot read it. `courses/:course_id/tabs` gives the tab's html_url; give that link to the user.

## Notes
<!-- Fill in after testing. -->
