# Preferences

- Cookie-based login is the design: UiA does not let students create API tokens. Don't propose token auth as a replacement. (2026-12-01)
- Login must stay hands-off apart from the Microsoft credentials and MFA: no manual cookie copying. (2026-12-01)
- The maintainer commits and pushes every change right away, with `type(scope): description` messages; their personal Stop hook (`.claude/settings.local.json`, not in git) enforces it. (2026-12-02)
