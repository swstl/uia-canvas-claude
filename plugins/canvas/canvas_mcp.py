#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=2.3,<3", "httpx>=0.28", "playwright>=1.50"]
# ///
"""Canvas LMS MCP server that logs in through a real browser instead of an API token.

  uv run canvas_mcp.py login       open a browser, log in once, save the session cookies
  uv run canvas_mcp.py get PATH    GET an API path or a Canvas page URL and print the JSON
  uv run canvas_mcp.py tool NAME '{"arg": 1}'   run one MCP tool and print its result
  uv run canvas_mcp.py serve       run the MCP server on stdio
  uv run canvas_mcp.py check       run the offline self-check
"""

import functools
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

import httpx

BASE = os.environ.get("CANVAS_URL", "https://uia.instructure.com").rstrip("/")
FEIDE_ORG = os.environ.get("CANVAS_FEIDE_ORG", "uia.no")
DATA = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "canvas-mcp"
COOKIES = DATA / "cookies.json"
PROFILE = DATA / "browser-profile"
MAX_PAGES = 50  # cap for all_pages, so one call can't walk a huge collection forever

_login_lock = threading.Lock()


class NotLoggedIn(Exception):
    pass


class CanvasError(Exception):
    pass


def log(msg):
    print(msg, file=sys.stderr, flush=True)  # stdout belongs to the MCP protocol in `serve`


# ---------------------------------------------------------------- login


def browser_path():
    """CANVAS_BROWSER, or a Chromium-based browser on PATH (the usual case on Linux)."""
    if path := os.environ.get("CANVAS_BROWSER"):
        return path
    for name in ("brave", "brave-browser", "google-chrome-stable", "google-chrome", "chromium", "chromium-browser"):
        if path := shutil.which(name):
            return path
    return None


def _launch(p, headless):
    """Persistent browser context: browser_path(), else installed Chrome or Edge in their standard
    locations (macOS, Windows, Linux), else Playwright's own Chromium, downloaded on first use.
    The login runs in its own profile, so which browser opens does not matter. Firefox and Safari
    can't be driven (Playwright only drives its own patched builds of them)."""
    from playwright.sync_api import Error as PlaywrightError

    opts = {"user_data_dir": PROFILE, "headless": headless}
    if path := browser_path():
        return p.chromium.launch_persistent_context(executable_path=path, **opts)
    for channel in ("chrome", "msedge"):
        try:
            return p.chromium.launch_persistent_context(channel=channel, **opts)
        except PlaywrightError:
            pass
    try:
        return p.chromium.launch_persistent_context(**opts)
    except PlaywrightError as e:
        if "Executable doesn't exist" not in str(e):
            raise
    log("No Chrome, Edge, Brave or Chromium found: downloading Playwright's Chromium once (about 150 MB).")
    subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], stdout=subprocess.DEVNULL)
    return p.chromium.launch_persistent_context(**opts)


def _feide_step(page):
    """Click through Feide's org picker and its Microsoft button. The user only types the Microsoft login."""
    from playwright.sync_api import Error as PlaywrightError

    try:
        if "idp.feide.no" not in page.url:
            return
        if "selectorg" in page.url:
            page.evaluate(
                "org => document.querySelector('li.orglist_item[org_id=\"' + org + '\"]')?.click()",
                FEIDE_ORG,
            )
            page.click("#selectorg_button", timeout=3000)
        elif page.locator("#microsoft-signin-button").count():
            page.click("#microsoft-signin-button", timeout=3000)
    except PlaywrightError:
        pass  # the page moved on mid-click; the next loop pass looks again


def login(interactive=True, timeout_s=300):
    """Log in with a persistent browser profile and save Canvas's cookies. Returns True on success.

    interactive=False runs headless and only succeeds while the identity provider still
    remembers this profile (e.g. after ticking "Stay signed in" at Microsoft).
    """
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright

    DATA.mkdir(parents=True, exist_ok=True)
    DATA.chmod(0o700)
    with _login_lock, sync_playwright() as p:
        try:
            ctx = _launch(p, headless=not interactive)
        except PlaywrightError as e:
            log(f"Could not start a browser. ({e})")
            return False
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(f"{BASE}/login")
            if interactive:
                log("Log in in the browser window. Feide's steps are clicked for you.")
                log('Pick "Yes" on Microsoft\'s "Stay signed in?" so later logins run without a window.')
            deadline = time.monotonic() + timeout_s
            while time.monotonic() < deadline:
                me = ctx.request.get(f"{BASE}/api/v1/users/self")
                if me.ok:
                    COOKIES.write_text(json.dumps(ctx.cookies([BASE])))
                    COOKIES.chmod(0o600)
                    name = json.loads(me.text().removeprefix("while(1);")).get("name")
                    log(f"Logged in to {BASE} as {name}.")
                    return True
                _feide_step(page)
                page.wait_for_timeout(1000)
            log(f"Login timed out after {timeout_s} s (stuck at {page.url.split('?')[0]}).")
            return False
        except PlaywrightError as e:  # e.g. the user closed the window
            log(f"Login aborted: {e}")
            return False
        finally:
            try:
                ctx.close()
            except PlaywrightError:
                pass


# ---------------------------------------------------------------- API


def api_url(path):
    """Accept an API path, a path without /api/v1, or a Canvas page URL; return an absolute API URL.

    Refuses other hosts so the session cookie never leaves Canvas.
    """
    if "://" in path:
        if urlsplit(path).netloc != urlsplit(BASE).netloc:
            raise CanvasError(f"Refusing {path}: only {BASE} gets the session cookie.")
        path = path[len(BASE) :] if path.startswith(BASE) else urlsplit(path).path
    path = "/" + path.lstrip("/")
    if not path.startswith("/api/"):
        path = "/api/v1" + path
    return BASE + path


def _get(path, params, all_pages):
    url, out = api_url(path), []
    cookies = json.loads(COOKIES.read_text()) if COOKIES.exists() else []
    if not cookies:
        raise NotLoggedIn
    with httpx.Client(
        cookies={c["name"]: c["value"] for c in cookies},
        headers={"Accept": "application/json"},  # stops the while(1); prefix on most endpoints
        follow_redirects=False,  # a redirect could carry the cookie to another host
        timeout=30,
    ) as client:
        for _ in range(MAX_PAGES):
            r = client.get(url, params=params)
            if r.status_code == 401 or (r.is_redirect and "/login" in r.headers.get("location", "")):
                raise NotLoggedIn
            if not r.is_success:
                raise CanvasError(f"GET {url} -> {r.status_code}: {r.text[:500]}")
            data = json.loads(r.text.removeprefix("while(1);"))
            if not (all_pages and isinstance(data, list)):
                return data
            out.extend(data)
            url, params = r.links.get("next", {}).get("url"), None
            if not url:
                return out
            api_url(url)  # host check on the next-page link
    return out  # ponytail: silently stops at MAX_PAGES; raise the cap if a real collection needs it


def pick(data, fields):
    """Keep only `fields` in each object (each item, for a list)."""
    if not fields:
        return data
    if isinstance(data, list):
        return [pick(item, fields) for item in data]
    if isinstance(data, dict):
        return {k: data[k] for k in fields if k in data}
    return data


def api_get(path, params=None, all_pages=False):
    """GET from Canvas. A missing or expired session first gets a headless re-login (works while
    Microsoft remembers the browser profile), then a browser window for the user to log in."""
    try:
        return _get(path, params, all_pages)
    except NotLoggedIn:
        relogged = COOKIES.exists() and login(interactive=False, timeout_s=20)
        if not (relogged or login(interactive=True)):
            raise
        return _get(path, params, all_pages)


# ---------------------------------------------------------------- text and data helpers


class _HtmlText(HTMLParser):
    BLOCK = {"p", "div", "br", "li", "tr", "table", "ul", "ol", "blockquote", "pre", "hr", "section",
             "h1", "h2", "h3", "h4", "h5", "h6"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.href, self.a_start, self.skip = [], None, 0, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.skip += 1
        if tag in self.BLOCK:
            self.out.append("\n")
        if tag == "li":
            self.out.append("- ")
        elif tag == "a":
            self.href, self.a_start = a.get("href"), len(self.out)
        elif tag == "img" and a.get("alt"):
            self.out.append(f"[image: {a['alt']}]")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
        if tag == "a" and self.href:
            href = BASE + self.href if self.href.startswith("/") else self.href
            if href.startswith("http") and href != "".join(self.out[self.a_start:]).strip():
                self.out.append(f" ({href})")
            self.href = None
        if tag in self.BLOCK and tag != "li":  # the next <li> starts its own line
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


_HTML_TAG = re.compile(r"<(p|div|br|span|a|ul|ol|li|h\d|table|strong|em|b|i|img|iframe)\b", re.I)


def html_text(s):
    """Canvas HTML (page bodies, messages, descriptions) as plain text; links kept as "text (url)"."""
    if not isinstance(s, str) or not _HTML_TAG.search(s):
        return s
    p = _HtmlText()
    p.feed(s)
    p.close()
    lines = (re.sub(r"[ \t\xa0]+", " ", line).strip() for line in "".join(p.out).splitlines())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def strip_html(data):
    if isinstance(data, list):
        return [strip_html(x) for x in data]
    if isinstance(data, dict):
        return {k: strip_html(v) for k, v in data.items()}
    return html_text(data)


def clip(s, n):
    return s if not isinstance(s, str) or len(s) <= n else f"{s[:n]}… [{len(s) - n} more characters]"


def local(ts):
    """Canvas UTC timestamp -> local time 'YYYY-MM-DD HH:MM'."""
    if not ts:
        return None
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")


def clean(d):
    """Drop empty values so tool output stays small."""
    return {k: v for k, v in d.items() if v not in (None, "", [], {})}


_cache = {}


def cached(key, fn, ttl=600):
    hit = _cache.get(key)
    if hit and time.monotonic() - hit[0] < ttl:
        return hit[1]
    value = fn()
    _cache[key] = (time.monotonic(), value)
    return value


def try_get(path, params=None, all_pages=False, default=None):
    """api_get that returns `default` on Canvas errors (pages a course has switched off give 403/404)."""
    try:
        return api_get(path, params, all_pages)
    except CanvasError:
        return default


# ---------------------------------------------------------------- courses and terms

_SEASON = {"VÅR": 0, "VAR": 0, "SPRING": 0, "SOMMER": 1, "SUMMER": 1, "HØST": 2, "HOST": 2, "FALL": 2, "AUTUMN": 2}


def term_key(name):
    """'2026 HØST' -> (2026, 2). Non-semester terms ('Standardsemester') -> None."""
    m = re.fullmatch(r"(\d{4})\s+(\S+)", (name or "").strip())
    return (int(m[1]), _SEASON[m[2].upper()]) if m and m[2].upper() in _SEASON else None


def every_course():
    return cached("courses", lambda: api_get("courses", {"per_page": 100, "include[]": ["term"]}, True))


def term_name(c):
    return (c.get("term") or {}).get("name")


def current_term(courses):
    """Latest semester term that has started (Jan-Jun = VÅR, Jul-Dec = HØST)."""
    today = date.today()
    now = (today.year, 0 if today.month <= 6 else 2)
    keys = [k for c in courses if (k := term_key(term_name(c))) and k <= now]
    return max(keys, default=None)


def current_courses():
    cs = every_course()
    cur = current_term(cs)
    return [c for c in cs if cur and term_key(term_name(c)) == cur]


def resolve_course(ref):
    """Course id, Canvas URL or code/name fragment ("IKT999", "databases") -> course dict (newest term wins)."""
    ref = str(ref).strip()
    m = re.search(r"/courses/(\d+)", ref)
    cid = int(m[1]) if m else int(ref) if ref.isdigit() else None
    cs = every_course()
    if cid:
        return next((c for c in cs if c["id"] == cid), {"id": cid, "course_code": str(cid), "name": str(cid)})
    q = re.sub(r"[\s-]", "", ref.lower())
    hits = [c for c in cs if q in re.sub(r"[\s-]", "", (c.get("course_code", "") + " " + c.get("name", "")).lower())]
    if not hits:
        raise CanvasError(f"No course matches {ref!r}. Call canvas_courses(term='all') to see them all.")
    return max(hits, key=lambda c: term_key(term_name(c)) or (0, 0))


def courses_for(course):
    return [resolve_course(course)] if course else current_courses()


def code(c):
    return c.get("course_code") or c.get("name") or str(c["id"])


def role(c):
    return ",".join(sorted({e["type"] for e in c.get("enrollments", [])})) or None


def resolve_assignment(c, ref):
    ref = str(ref).strip()
    m = re.search(r"/assignments/(\d+)", ref)
    if m or ref.isdigit():
        return int(m[1] if m else ref)
    rows = api_get(f"courses/{c['id']}/assignments", {"per_page": 100, "search_term": ref}, True)
    if not rows:
        names = [a["name"] for a in api_get(f"courses/{c['id']}/assignments", {"per_page": 100}, True)]
        raise CanvasError(f"No assignment in {code(c)} matches {ref!r}. Its assignments: {'; '.join(names) or 'none'}")
    return rows[0]["id"]


# ---------------------------------------------------------------- tools
# Each returns plain data; serve() wraps them as MCP tools and `tool` on the CLI calls them directly.

TAB_TOOL = {
    "announcements": "canvas_announcements",
    "modules": "canvas_modules",
    "assignments": "canvas_assignments, canvas_submission",
    "grades": "canvas_grades, canvas_assignments",
    "search": "canvas_search",
    "home": "canvas_course (home)",
    "syllabus": "canvas_get courses/<id>?include[]=syllabus_body",
    "people": "canvas_get courses/<id>/users",
    "discussions": "canvas_get courses/<id>/discussion_topics",
    "quizzes": "canvas_get courses/<id>/quizzes",
    "pages": "canvas_get courses/<id>/pages",
    "files": "canvas_get courses/<id>/folders, canvas_download",
}


def canvas_courses(term: str = "current"):
    """List your Canvas courses with id, code, name, term and your role.

    term: "current" (this semester, the default), "all", or a term name such as "2026 VÅR".
    Other tools take a course as its id or any part of its code or name ("IKT999", "databases").
    """
    cs = every_course()
    if term == "current":
        cs = current_courses()
    elif term != "all":
        cs = [c for c in cs if (term_name(c) or "").lower() == term.lower()]
    cs = sorted(cs, key=lambda c: (term_key(term_name(c)) or (0, 0), code(c)), reverse=True)
    return [clean({"id": c["id"], "code": code(c), "name": c.get("name"), "term": term_name(c), "role": role(c)})
            for c in cs]


def canvas_course(course: str):
    """Overview of one course: its menu (which pages it has, and the tool that reads each), what Home
    shows, total grade, latest announcements, and assignments still open. Start here for a course."""
    c = resolve_course(course)
    cid = c["id"]
    tabs = try_get(f"courses/{cid}/tabs", {"per_page": 100}, True, [])
    menu = [clean({"label": t["label"], "page": t["id"] if t["type"] == "internal" else "external tool",
                   "read_with": TAB_TOOL.get(t["id"]), "url": t.get("full_url") or BASE + t["html_url"]})
            for t in tabs if not t.get("hidden")]
    info = try_get(f"courses/{cid}", {"include[]": ["syllabus_body"]}, default={})
    home = {"shows": info.get("default_view")}
    if info.get("default_view") == "wiki":
        fp = try_get(f"courses/{cid}/front_page", default={})
        home["front_page"] = clean({"title": fp.get("title"), "text": clip(html_text(fp.get("body")), 1500)})
    elif info.get("syllabus_body"):
        home["syllabus"] = clip(html_text(info["syllabus_body"]), 1500)
    news = try_get(f"courses/{cid}/discussion_topics", {"only_announcements": "true", "per_page": 5}, default=[])
    open_work = [a for a in canvas_assignments(str(cid), "upcoming")][:10]
    return clean({
        "id": cid, "code": code(c), "name": c.get("name"), "term": term_name(c), "role": role(c),
        "url": f"{BASE}/courses/{cid}", "home": clean(home), "menu": menu,
        "grade": (canvas_grades(str(cid)) or [None])[0],
        "latest_announcements": [clean({"title": a["title"], "posted": local(a.get("posted_at")), "id": a["id"]})
                                 for a in news[:5]],
        "upcoming_assignments": open_work,
    })


def canvas_announcements(course: str | None = None, days: int = 60, limit: int = 20, full_text: bool = False):
    """Announcements (Kunngjøringer): messages from teachers about changes, deadlines, exams, rooms.

    course: one course (id or code); default is every course this semester.
    days: how far back to look. full_text: return whole messages instead of the first 800 characters.
    Newest first. Attachments come with a file_id for canvas_download.
    """
    cs = {f"course_{c['id']}": c for c in courses_for(course)}
    start = (date.today() - timedelta(days=days)).isoformat()
    rows, keys = [], list(cs)
    for i in range(0, len(keys), 10):  # Canvas takes a limited number of context codes per call
        rows += api_get("announcements", {"context_codes[]": keys[i:i + 10], "start_date": start,
                                          "end_date": (date.today() + timedelta(days=1)).isoformat(),
                                          "per_page": 100}, True)
    rows.sort(key=lambda a: a.get("posted_at") or "", reverse=True)
    return [clean({
        "course": code(cs.get(a.get("context_code"), {"id": 0})), "id": a["id"], "title": a.get("title"),
        "posted": local(a.get("posted_at")), "author": (a.get("author") or {}).get("display_name"),
        "unread": a.get("read_state") == "unread" or None,
        "text": html_text(a.get("message")) if full_text else clip(html_text(a.get("message")), 800),
        "attachments": [{"name": f.get("display_name"), "file_id": f.get("id")} for f in a.get("attachments") or []],
        "url": a.get("html_url"),
    }) for a in rows[:limit]]


def canvas_modules(course: str, module: str | None = None):
    """Modules (Moduler): the course's structure, usually lecture slides, notes, exercises, links and
    recordings week by week. This is the only reliable way to reach course files: most UiA courses
    hide the Files page. module: limit to modules whose name contains this text (or a module id).

    Each item has a type and what to call next:
      File -> canvas_download(file_id)          Page -> canvas_get(get, text=True)
      Assignment -> canvas_submission(course, id)  Quiz/Discussion -> canvas_get(get, text=True)
      ExternalUrl / ExternalTool -> link (Panopto recordings, YouTube, outside sites)
    """
    c = resolve_course(course)
    mods = api_get(f"courses/{c['id']}/modules", {"include[]": ["items"], "per_page": 100}, True)
    if module:
        mods = [m for m in mods if str(m["id"]) == str(module) or module.lower() in m["name"].lower()]
    out = []
    for m in mods:
        items = m.get("items")
        if items is None:  # Canvas leaves items out of very large modules
            items = try_get(f"courses/{c['id']}/modules/{m['id']}/items", {"per_page": 100}, True, [])
        rows = []
        for it in items:
            t = it["type"]
            row = {"type": t, "title": it.get("title")}
            if t == "File":
                row["file_id"] = it.get("content_id")
            elif t in ("Page", "Assignment", "Quiz", "Discussion"):
                row["id"] = it.get("content_id") or it.get("page_url")
                row["get"] = it.get("url")
            elif t in ("ExternalUrl", "ExternalTool"):
                row["link"] = it.get("external_url")
            rows.append(clean(row))
        out.append(clean({"module": m["name"], "id": m["id"], "unlock_at": local(m.get("unlock_at")),
                          "items": rows}))
    if not out and not module:
        return {"note": f"{code(c)} has no modules. Its material is usually on Home (canvas_course shows it), "
                        "in announcements, or in a course outside Canvas."}
    return out


def _assignment_row(c, a):
    s = a.get("submission") or {}
    return clean({
        "course": code(c), "id": a["id"], "name": a.get("name"), "due": local(a.get("due_at")),
        "points": a.get("points_possible"), "submit_by": ",".join(a.get("submission_types") or []),
        "status": s.get("workflow_state"), "submitted": local(s.get("submitted_at")),
        "score": s.get("score"), "grade": s.get("grade"), "late": s.get("late") or None,
        "missing": s.get("missing") or None, "graded": local(s.get("graded_at")), "url": a.get("html_url"),
    })


def canvas_assignments(course: str | None = None, status: str = "all"):
    """Assignments (Oppgaver) with your own result: due date, points, whether and when you submitted,
    score, grade, late/missing flags.

    course: one course (id or code); default is every course this semester.
    status: "all", "upcoming" (due later, not handed in), "missing", "unsubmitted", "submitted"
    (waiting for grading) or "graded". For teacher comments, rubric and your files, use canvas_submission.
    """
    now = datetime.now(timezone.utc).isoformat()
    out = []
    for c in courses_for(course):
        rows = try_get(f"courses/{c['id']}/assignments",
                       {"include[]": ["submission"], "order_by": "due_at", "per_page": 100}, True, [])
        for a in rows:
            s = a.get("submission") or {}
            state, types = s.get("workflow_state"), set(a.get("submission_types") or [])
            needs_work = state == "unsubmitted" and not types <= {"none", "not_graded", "on_paper"}
            keep = {
                "all": True,
                "upcoming": needs_work and (a.get("due_at") or "9999") > now,
                "missing": bool(s.get("missing")) or (needs_work and (a.get("due_at") or "9999") < now),
                "unsubmitted": state == "unsubmitted",
                "submitted": state in ("submitted", "pending_review"),
                "graded": state == "graded",
            }.get(status)
            if keep is None:
                raise CanvasError(f"Unknown status {status!r}.")
            if keep:
                out.append(_assignment_row(c, a))
    return sorted(out, key=lambda r: r.get("due") or "9999")


def canvas_submission(course: str, assignment: str):
    """One assignment in full plus your delivery and its result: description, rubric, what you handed
    in (files, text, link), every attempt, score and grade, teacher comments and rubric marks.
    assignment: its id, URL, or part of its name."""
    c = resolve_course(course)
    aid = resolve_assignment(c, assignment)
    a = api_get(f"courses/{c['id']}/assignments/{aid}")
    s = try_get(f"courses/{c['id']}/assignments/{aid}/submissions/self",
                {"include[]": ["submission_comments", "rubric_assessment", "submission_history"]}, default={})
    crit = {r["id"]: r for r in a.get("rubric") or []}
    files = lambda sub: [{"name": f.get("display_name"), "file_id": f.get("id")} for f in sub.get("attachments") or []]
    return clean({
        "course": code(c), "id": a["id"], "name": a.get("name"), "url": a.get("html_url"),
        "due": local(a.get("due_at")), "unlock": local(a.get("unlock_at")), "lock": local(a.get("lock_at")),
        "points": a.get("points_possible"), "grading": a.get("grading_type"),
        "submit_by": a.get("submission_types"), "allowed_attempts": a.get("allowed_attempts"),
        "external_tool": (a.get("external_tool_tag_attributes") or {}).get("url"),
        "description": html_text(a.get("description")),
        "rubric": [clean({"criterion": r.get("description"), "points": r.get("points"),
                          "details": html_text(r.get("long_description")),
                          "ratings": [f"{x.get('points')}: {x.get('description')}" for x in r.get("ratings") or []]})
                   for r in a.get("rubric") or []],
        "submission": clean({
            "status": s.get("workflow_state"), "submitted": local(s.get("submitted_at")),
            "attempt": s.get("attempt"), "type": s.get("submission_type"), "late": s.get("late") or None,
            "missing": s.get("missing") or None, "excused": s.get("excused") or None,
            "score": s.get("score"), "grade": s.get("grade"), "graded": local(s.get("graded_at")),
            "points_deducted": s.get("points_deducted"), "text": html_text(s.get("body")), "link": s.get("url"),
            "files": files(s),
            "attempts": [clean({"attempt": h.get("attempt"), "submitted": local(h.get("submitted_at")),
                                "score": h.get("score"), "files": files(h)})
                         for h in s.get("submission_history") or [] if h.get("submitted_at")],
            "comments": [clean({"author": m.get("author_name"), "at": local(m.get("created_at")),
                                "text": m.get("comment"),
                                "files": [{"name": f.get("display_name"), "file_id": f.get("id")}
                                          for f in m.get("attachments") or []]})
                         for m in s.get("submission_comments") or []],
            "rubric_marks": [clean({"criterion": (crit.get(k) or {}).get("description", k), "points": v.get("points"),
                                    "comments": v.get("comments")})
                             for k, v in (s.get("rubric_assessment") or {}).items()],
        }),
    })


def canvas_grades(course: str | None = None):
    """Course totals (Vurderinger): current score (graded work so far) and final score (missing work
    counted as 0), with letter grades when the course uses them. Default: every course this semester.
    Per-assignment scores are in canvas_assignments."""
    out = []
    for c in courses_for(course):
        for e in try_get(f"courses/{c['id']}/enrollments", {"user_id": "self", "per_page": 20}, True, []):
            g = e.get("grades") or {}
            out.append(clean({"course": code(c), "role": e.get("type"), "current_score": g.get("current_score"),
                              "current_grade": g.get("current_grade"), "final_score": g.get("final_score"),
                              "final_grade": g.get("final_grade"),
                              "note": "teacher hides course totals" if c.get("hide_final_grades") else None}))
    return out


def canvas_upcoming(days: int = 14):
    """What is due or happening soon across all courses (the planner on the dashboard): assignments,
    quizzes, discussions and events from yesterday to `days` ahead, with done/missing flags, plus every
    missing assignment in this semester's courses."""
    start, end = date.today() - timedelta(days=1), date.today() + timedelta(days=days)
    items = api_get("planner/items", {"start_date": start.isoformat(), "end_date": end.isoformat(),
                                      "per_page": 100}, True)
    cur = {c["id"]: c for c in current_courses()}
    missing = try_get("users/self/missing_submissions", {"include[]": ["course"], "per_page": 100}, True, [])
    return {
        "planner": [clean({
            "date": local(p.get("plannable_date")), "course": p.get("context_name"), "type": p.get("plannable_type"),
            "title": (p.get("plannable") or {}).get("title") or (p.get("plannable") or {}).get("name"),
            "submitted": (p.get("submissions") or {}).get("submitted") if isinstance(p.get("submissions"), dict) else None,
            "graded": (p.get("submissions") or {}).get("graded") if isinstance(p.get("submissions"), dict) else None,
            "missing": (p.get("submissions") or {}).get("missing") if isinstance(p.get("submissions"), dict) else None,
            "url": BASE + p["html_url"] if (p.get("html_url") or "").startswith("/") else p.get("html_url"),
        }) for p in items],
        "missing_this_semester": [clean({"course": code(cur[m["course_id"]]), "id": m["id"], "name": m.get("name"),
                                         "due": local(m.get("due_at")), "url": m.get("html_url")})
                                  for m in missing if m.get("course_id") in cur],
    }


def _index(c):
    """Searchable titles and texts of one course (cached 10 minutes)."""
    def build():
        cid, rows = c["id"], []
        for m in try_get(f"courses/{cid}/modules", {"include[]": ["items"], "per_page": 100}, True, []):
            for it in m.get("items") or []:
                if it["type"] != "SubHeader":
                    rows.append({"type": it["type"], "title": it.get("title"), "where": f"module: {m['name']}",
                                 "file_id": it.get("content_id") if it["type"] == "File" else None,
                                 "get": it.get("url"), "link": it.get("external_url")})
        for a in try_get(f"courses/{cid}/assignments", {"per_page": 100}, True, []):
            rows.append({"type": "Assignment", "title": a.get("name"), "id": a["id"], "url": a.get("html_url"),
                         "text": html_text(a.get("description"))})
        for a in try_get(f"courses/{cid}/discussion_topics", {"only_announcements": "true", "per_page": 100}, True, []):
            rows.append({"type": "Announcement", "title": a.get("title"), "id": a["id"], "url": a.get("html_url"),
                         "posted": local(a.get("posted_at")), "text": html_text(a.get("message"))})
        for a in try_get(f"courses/{cid}/discussion_topics", {"per_page": 100}, True, []):
            rows.append({"type": "Discussion", "title": a.get("title"), "id": a["id"], "url": a.get("html_url"),
                         "text": html_text(a.get("message"))})
        for p in try_get(f"courses/{cid}/pages", {"per_page": 100}, True, []):
            rows.append({"type": "Page", "title": p.get("title"), "get": f"{BASE}/api/v1/courses/{cid}/pages/{p['url']}",
                         "url": p.get("html_url")})
        for f in try_get(f"courses/{cid}/files", {"per_page": 100}, True, []):
            rows.append({"type": "File", "title": f.get("display_name"), "file_id": f["id"]})
        return rows
    return cached(f"index:{c['id']}", build)


def canvas_search(query: str, course: str | None = None, all_courses: bool = False, limit: int = 30):
    """Find anything by words: lecture files, pages, assignments, announcements, discussions, links.

    Searches titles and text of everything in the course (all words must appear), and also runs
    Canvas's IgniteAI smart search (meaning-based, covers announcements, assignments, pages and
    discussions). course: one course; default this semester's courses; all_courses=True searches every
    course you have ever had (slow the first time, about a minute).
    """
    cs = [resolve_course(course)] if course else every_course() if all_courses else current_courses()
    words = query.lower().split()
    hits = []
    for c in cs:
        for r in _index(c):
            title, text = (r.get("title") or "").lower(), (r.get("text") or "").lower()
            if all(w in title + " " + text for w in words):
                snippet = None
                if r.get("text") and not all(w in title for w in words):
                    i = text.find(words[0])
                    snippet = "…" + r["text"][max(0, i - 80):i + 160].replace("\n", " ") + "…"
                hits.append(clean({**{k: v for k, v in r.items() if k != "text"}, "course": code(c),
                                   "match": "title" if all(w in title for w in words) else "text", "snippet": snippet}))
    hits.sort(key=lambda h: h["match"] != "title")
    smart, notes = [], []
    for c in cs[:8]:  # smart search is one call per course; keep it to a handful
        r = try_get(f"courses/{c['id']}/smartsearch", {"q": query, "per_page": 10}, default={})
        if r.get("status") == "index_incomplete":
            notes.append(f"{code(c)}: smart search index still building, results may be partial")
        smart += [clean({"course": code(c), "type": x.get("content_type"), "title": x.get("title"),
                         "relevance": int(float(x.get("relevance") or 0)), "url": x.get("html_url"),
                         "snippet": clip(html_text(x.get("body")), 200)})
                  for x in r.get("results") or [] if float(x.get("relevance") or 0) >= 50]
    smart.sort(key=lambda x: -x.get("relevance", 0))
    return clean({"matches": hits[:limit], "smart_search": smart[:15], "notes": notes,
                  "searched": [code(c) for c in cs]})


def canvas_download(file: str, dest_dir: str | None = None):
    """Download a Canvas file (lecture slides, PDFs, attachments, your own submitted files) to disk and
    return its path, so you can open it with Read. file: file id or a URL containing /files/<id>.
    dest_dir: folder to save in (default ~/Downloads/canvas). An existing file with the same name is
    replaced."""
    m = re.search(r"/files/(\d+)", str(file))
    fid = m[1] if m else str(file).strip()
    if not fid.isdigit():
        raise CanvasError(f"Not a file id or file URL: {file!r}")
    meta = api_get(f"files/{fid}")
    if meta.get("locked_for_user"):
        raise CanvasError(f"{meta.get('display_name')} is locked: {html_text(meta.get('lock_explanation'))}")
    url = meta.get("url") or ""
    api_url(url)  # host check before the cookie is sent
    cookies = {x["name"]: x["value"] for x in json.loads(COOKIES.read_text())}
    with httpx.Client(cookies=cookies, follow_redirects=False, timeout=120) as client:
        r = client.get(url)
    if r.is_redirect:  # the file itself lives on Instructure's file store; fetch it without our cookie
        with httpx.Client(follow_redirects=True, timeout=300) as plain:
            r = plain.get(r.headers["location"])
    if not r.is_success:
        raise CanvasError(f"Download of {meta.get('display_name')} failed: HTTP {r.status_code}")
    folder = Path(dest_dir).expanduser() if dest_dir else Path.home() / "Downloads" / "canvas"
    folder.mkdir(parents=True, exist_ok=True)
    name = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", meta.get("display_name") or meta.get("filename") or fid)
    path = folder / name
    path.write_bytes(r.content)
    return {"path": str(path), "name": name, "size": len(r.content), "content_type": meta.get("content-type")}


def canvas_inbox(conversation: str | None = None, scope: str = "inbox", limit: int = 20):
    """Inbox (Innboks): Canvas messages. Without `conversation`, lists conversations (newest first);
    with a conversation id, returns every message in it. Reading here does not mark anything as read.
    scope: inbox, unread, starred, sent or archived."""
    if conversation:
        cv = api_get(f"conversations/{conversation}", {"auto_mark_as_read": "false"})
        names = {p["id"]: p.get("name") for p in cv.get("participants") or []}
        return clean({"subject": cv.get("subject"), "course": cv.get("context_name"),
                      "messages": [clean({"from": names.get(m.get("author_id")), "at": local(m.get("created_at")),
                                          "text": m.get("body"),
                                          "files": [{"name": f.get("display_name"), "file_id": f.get("id")}
                                                    for f in m.get("attachments") or []]})
                                   for m in cv.get("messages") or []]})
    rows = api_get("conversations", {"scope": scope, "per_page": min(limit, 100)})
    return [clean({"id": x["id"], "subject": x.get("subject"), "course": x.get("context_name"),
                   "last_at": local(x.get("last_message_at")), "unread": x.get("workflow_state") == "unread" or None,
                   "messages": x.get("message_count"), "with": [p.get("name") for p in x.get("participants") or []][:6],
                   "last": clip(x.get("last_message"), 200)}) for x in rows[:limit]]


def canvas_get(path: str, params: dict | None = None, all_pages: bool = False, fields: list[str] | None = None,
               text: bool = False):
    """GET any Canvas REST API endpoint and return the JSON, for anything the other tools don't cover.

    On the first call, or when the session has expired, this opens a browser window where the user logs
    in (Feide, then Microsoft with MFA). The call waits up to 5 minutes for that, so tell the user to look
    for the window if a call takes long.

    path: an API path ("/api/v1/courses"), the same without "/api/v1" ("courses/123/assignments"), an
    API URL from another result (module item "get"), or a Canvas page URL copied from the browser.
    params: query parameters, e.g. {"per_page": 100, "include[]": ["syllabus_body"]}.
    all_pages: follow the Link: next headers and join every page of a list.
    fields: keep only these top-level keys of each returned object, e.g. ["id", "name", "term"]. Use it
    on lists: full Canvas objects are large and long lists overflow the tool result.
    text: turn HTML fields (page bodies, messages, descriptions) into plain text.
    """
    data = pick(api_get(path, params, all_pages), fields)
    return strip_html(data) if text else data


def canvas_login():
    """Open the browser login window now (e.g. after a login error, or to switch account)."""
    if not login(interactive=True):
        raise NotLoggedIn
    _cache.clear()
    return {"logged_in_as": api_get("users/self").get("name")}


TOOLS = [canvas_courses, canvas_course, canvas_announcements, canvas_modules, canvas_assignments,
         canvas_submission, canvas_grades, canvas_upcoming, canvas_search, canvas_download, canvas_inbox,
         canvas_get, canvas_login]


# ---------------------------------------------------------------- MCP


def serve():
    from mcp.server import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError

    server = MCPServer(
        "canvas",
        instructions=f"Read access to Canvas LMS at {BASE} as the logged-in user. Start with canvas_courses or "
        "canvas_course; the canvas skill describes every Canvas page and which tool reads it.",
    )

    def as_tool(fn):
        @functools.wraps(fn)
        def run(*args, **kwargs):
            try:
                return json.dumps(fn(*args, **kwargs), ensure_ascii=False, separators=(",", ":"))
            except NotLoggedIn:
                raise ToolError(
                    "Canvas login failed: the browser window was closed, timed out after 5 minutes, or could "
                    "not open (no display or no browser). Ask the user to try again, or call canvas_login.")
            except CanvasError as e:
                raise ToolError(str(e))
        return run

    for fn in TOOLS:
        server.tool()(as_tool(fn))
    logging.getLogger("httpx").setLevel(logging.WARNING)  # one INFO line per request is noise
    server.run()


# ---------------------------------------------------------------- CLI


def check():
    """Offline self-check of the URL mapping, cookie host guard, HTML-to-text and term logic."""
    api = BASE + "/api/v1"
    assert api_url("/api/v1/courses") == api + "/courses"
    assert api_url("courses/1/assignments") == api + "/courses/1/assignments"
    assert api_url(f"{BASE}/courses/123/discussion_topics/456") == api + "/courses/123/discussion_topics/456"
    assert api_url(f"{BASE}/api/v1/courses?page=2&per_page=10") == api + "/courses?page=2&per_page=10"
    rows = [{"id": 1, "name": "A", "big": "x" * 999}, {"id": 2, "big": "y"}]
    assert pick(rows, ["id", "name"]) == [{"id": 1, "name": "A"}, {"id": 2}]
    assert pick(rows, None) is rows and pick({"id": 3, "x": 0}, ["id"]) == {"id": 3}
    for bad in ("https://evil.example/api/v1/courses", "https://uia.instructure.com.evil.example/x"):
        try:
            api_url(bad)
            raise AssertionError(f"host guard let {bad} through")
        except CanvasError:
            pass
    html = '<p>Hei <strong>alle</strong></p><ul><li>One</li><li><a href="/courses/1/files/2">slides</a></li></ul><script>x()</script>'
    assert html_text(html) == f"Hei alle\n\n- One\n- slides ({BASE}/courses/1/files/2)", repr(html_text(html))
    assert html_text("plain text, no tags") == "plain text, no tags" and html_text(None) is None
    assert strip_html({"a": ["<p>x</p>"]}) == {"a": ["x"]}
    assert term_key("2026 HØST") == (2026, 2) and term_key("2024 VÅR") == (2024, 0)
    assert term_key("Standardsemester") is None and term_key("2023 VÅR-2023 HØST") is None
    fake = [{"term": {"name": n}} for n in ("2025 HØST", "2026 VÅR", "2099 VÅR", "Standardsemester")]
    assert current_term(fake) in ((2026, 0), (2025, 2))
    assert clip("abcdef", 3) == "abc… [3 more characters]" and clean({"a": None, "b": 0, "c": []}) == {"b": 0}
    pyproject = Path(__file__).with_name("pyproject.toml")
    if pyproject.exists():  # the uvx package and `uv run canvas_mcp.py` must install the same dependencies
        import tomllib

        project = tomllib.loads(pyproject.read_text())["project"]
        inline = re.search(r"# dependencies = (\[.*\])", Path(__file__).read_text(encoding="utf-8"))[1]
        assert json.loads(inline) == project["dependencies"], \
            "dependencies differ between pyproject.toml and the script header"
        for manifest in ("manifest.json", ".claude-plugin/plugin.json"):  # Claude Desktop bundle, Claude Code plugin
            version = json.loads((pyproject.parent / manifest).read_text())["version"]
            assert version == project["version"], f"{manifest} has version {version}, pyproject.toml {project['version']}"
    print("ok")


def main():
    for stream in (sys.stdout, sys.stderr):  # Windows pipes default to cp1252, which can't print every name
        stream.reconfigure(encoding="utf-8")
    cmd, *args = sys.argv[1:] or ["serve"]
    tools = {fn.__name__: fn for fn in TOOLS}
    try:
        if cmd == "login":
            sys.exit(0 if login(interactive=True) else 1)
        elif cmd == "get" and args:
            print(json.dumps(api_get(args[0], all_pages="--all" in args), indent=2, ensure_ascii=False))
        elif cmd == "tool" and args and args[0] in tools:
            kwargs = json.loads(args[1]) if len(args) > 1 else {}
            print(json.dumps(tools[args[0]](**kwargs), indent=2, ensure_ascii=False))
        elif cmd == "serve":
            serve()
        elif cmd == "check":
            check()
        else:
            sys.exit(__doc__ + "\n  tools: " + ", ".join(tools))
    except NotLoggedIn:
        sys.exit(f"Not logged in. Run: {Path(sys.argv[0]).name} login")
    except CanvasError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
