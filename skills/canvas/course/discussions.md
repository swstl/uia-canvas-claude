# Discussions (Diskusjoner)

Canvas page: `/courses/:course_id/discussion_topics`
Status: draft. Endpoints come from the Canvas API docs and are not yet tested against UiA.

## What is here
Discussion threads: questions to the teacher, weekly discussion tasks, Q&A forums.

## How to fetch it
- `courses/:course_id/discussion_topics?per_page=100`: topics (title, message as HTML, posted_at, discussion_subentry_count). Announcements are left out here.
- `courses/:course_id/discussion_topics/:topic_id`: one topic, including its opening message.
- `courses/:course_id/discussion_topics/:topic_id/view`: every reply as a tree (view[].message, user_id, replies[]) plus participants (id to name). It does not include the opening message; fetch the topic for that.
- A topic set to "post before seeing replies" refuses `/view` until the user has posted.

## Notes
<!-- Fill in after testing. -->
