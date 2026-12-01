# Panopto Video

Canvas page: course menu "Panopto Video"
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Lecture recordings. Module items of type ExternalTool often point here too. It is an external tool (LTI): the content lives in another service, and the Canvas REST API cannot read it. `courses/:course_id/tabs` gives the tab's html_url; give that link to the user.

## Notes
<!-- Fill in after testing. -->
