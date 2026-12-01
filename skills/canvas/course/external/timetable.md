# Timeplan

Canvas page: course menu "Timeplan"
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
The course timetable (lecture times and rooms) from UiA's timetable system. Canvas calendar_events may not include these. It is an external tool (LTI): the content lives in another service, and the Canvas REST API cannot read it. `courses/:course_id/tabs` gives the tab's html_url; give that link to the user.

## Notes
<!-- Fill in after testing. -->
