# Announcements (Kunngjøringer)

Canvas page: `/courses/:course_id/announcements`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Messages from teachers to the whole course: changes, room swaps, exam info.

## How to fetch it
- `courses/:course_id/discussion_topics?only_announcements=true&per_page=100`: every announcement (title, message as HTML, posted_at, author.display_name).
- `announcements?context_codes[]=course_<id>&start_date=YYYY-MM-DD`: across several courses. Without start_date it only covers the last 14 days.

## Notes
<!-- Fill in after testing. -->
