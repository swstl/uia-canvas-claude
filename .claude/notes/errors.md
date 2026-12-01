# Errors

- **Foreign-host URL triggered a 45 s headless login instead of being refused**: `_get` checked for cookies before `api_url()` ran the host guard. Fix: build the URL first. (2026-12-01)
