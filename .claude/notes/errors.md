# Errors

- **Foreign-host URL triggered a 45 s headless login instead of being refused**: `_get` checked for cookies before `api_url()` ran the host guard. Fix: build the URL first. (2026-12-01)
- **Survey script re-ran an old probe on `import glob`**: a scratch file named `glob.py` next to the script shadowed the stdlib module. Fix: never name scratch scripts after stdlib modules; run with `python -I` where possible. (2026-12-02)
