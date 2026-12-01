# Timetable (Timeplan)

Course menu tab, external tool. In about 20 courses; each course has its own Timeplan tool id. Survey: 41 UiA courses (2023-2026) seen from one student account, checked 2026-12-02.

Lecture and lab times and rooms from UiA's timetable system (TP). The tool opens `https://tp.educloud.no/uia/timeplan/`. Current UiA courses keep lectures there, not in the Canvas calendar (calendar_events is empty for them), so for "when/where is the lecture" send the user to TP or the Timeplan tab. Room changes are announced in announcements.

It is an external tool (LTI): the content lives in another service and the Canvas REST API cannot read it. `canvas_course` lists the tab with its URL; give that link to the user.
