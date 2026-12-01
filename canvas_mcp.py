#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp>=2.3,<3", "httpx>=0.28", "playwright>=1.50"]
# ///
"""Canvas LMS MCP server that logs in through a real browser instead of an API token.

  uv run canvas_mcp.py login       open a browser, log in once, save the session cookies
  uv run canvas_mcp.py get PATH    GET an API path or a Canvas page URL and print the JSON
  uv run canvas_mcp.py serve       run the MCP server on stdio
  uv run canvas_mcp.py check       run the offline self-check
"""

import json
import os
import shutil
import sys
import threading
import time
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
    """A Chromium-based browser already on the machine, else Playwright's own Chromium."""
    if path := os.environ.get("CANVAS_BROWSER"):
        return path
    for name in ("brave", "google-chrome-stable", "google-chrome", "chromium"):
        if path := shutil.which(name):
            return path
    return None  # needs: uv run --with playwright playwright install chromium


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
            ctx = p.chromium.launch_persistent_context(
                PROFILE, headless=not interactive, executable_path=browser_path()
            )
        except PlaywrightError as e:
            log(f"Could not start the browser: {e}")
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


# ---------------------------------------------------------------- MCP


def serve():
    from mcp.server import MCPServer
    from mcp.server.mcpserver.exceptions import ToolError

    server = MCPServer(
        "canvas",
        instructions=f"Read access to Canvas LMS at {BASE} as the logged-in user, via the REST API.",
    )

    @server.tool()
    def canvas_get(
        path: str, params: dict | None = None, all_pages: bool = False, fields: list[str] | None = None
    ) -> str:
        """GET any Canvas REST API endpoint and return the JSON.

        On the first call, or when the session has expired, this opens a browser window where the
        user logs in (Feide, then Microsoft with MFA). The call waits up to 5 minutes for that, so
        tell the user to look for the window if a call takes long.

        path:an API path ("/api/v1/courses"), the same without "/api/v1" ("courses/123/assignments"),
        or a Canvas page URL copied from the browser, which is mapped onto the matching API path.
        params: query parameters, e.g. {"per_page": 100, "include[]": ["syllabus_body"]}.
        all_pages: follow the Link: next headers and join every page of a list.
        fields: keep only these top-level keys of each returned object, e.g. ["id", "name", "term"].
        Use it on lists: full Canvas objects are large and long lists overflow the tool result.

        Start with "courses?enrollment_state=active" for course ids, then "courses/<id>/tabs" for a
        course's menu. The canvas skill maps every Canvas page to its endpoints.
        """
        try:
            return json.dumps(pick(api_get(path, params, all_pages), fields), ensure_ascii=False)
        except NotLoggedIn:
            raise ToolError(
                "Canvas login failed: the browser window was closed, timed out after 5 minutes, "
                "or could not open (no display). Ask the user to try again, or to run: "
                f"uv run {Path(__file__).resolve()} login"
            )
        except CanvasError as e:
            raise ToolError(str(e))

    server.run()


# ---------------------------------------------------------------- CLI


def check():
    """Offline self-check of the URL mapping and the cookie host guard."""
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
    print("ok")


def main():
    cmd, *args = sys.argv[1:] or ["serve"]
    if cmd == "login":
        sys.exit(0 if login(interactive=True) else 1)
    elif cmd == "get" and args:
        try:
            data = api_get(args[0], all_pages="--all" in args)
        except NotLoggedIn:
            sys.exit(f"Not logged in. Run: uv run {sys.argv[0]} login")
        except CanvasError as e:
            sys.exit(str(e))
        print(json.dumps(data, indent=2, ensure_ascii=False))
    elif cmd == "serve":
        serve()
    elif cmd == "check":
        check()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
