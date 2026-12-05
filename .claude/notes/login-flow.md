# Login flow

- UiA chain: uia.instructure.com/login → idp.feide.no selectorg (org list `li.orglist_item[org_id="uia.no"]`, hidden until filtered; JS `.click()` works, then `#selectorg_button`) → feide/login with `#microsoft-signin-button` → login.microsoftonline.com (MFA). (2026-12-01)
- Headless refresh reaches the Microsoft page with no saved session and then stops; it only passes when the profile kept Microsoft's "Stay signed in" cookie. A real first login needs the user (MFA), it cannot be tested from here. (2026-12-01)
- UiA blocks student-created API tokens (profile settings tooltip), hence cookie auth. Canvas accepts session cookies on /api/v1 GETs; writes need `X-CSRF-Token` = URL-decoded `_csrf_token` cookie. (2026-12-01)
- Browser order in `_launch`: CANVAS_BROWSER, Chromium-family on PATH, channel chrome, msedge, then Playwright's Chromium, auto-installed via `python -m playwright install chromium` on "Executable doesn't exist". Playwright can't drive branded Firefox/Safari. (2026-12-05)
