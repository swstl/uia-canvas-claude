#!/usr/bin/env python3
"""Block commits and pushes that contain credentials. Run by .githooks/pre-commit and pre-push.

  check_secrets.py --staged        scan what is about to be committed
  check_secrets.py <git-log-args>  scan the lines those commits add (pre-push passes a range)
  check_secrets.py                 scan every tracked file in the working tree
  check_secrets.py --self-test     check the patterns themselves

Exits 1 and lists each hit. A line containing "secret-scan: allow" is skipped (for docs and tests).
"""

import re
import subprocess
import sys

# Files that must never be tracked, whatever they contain.
BAD_PATHS = re.compile(
    r"(^|/)(cookies\.json|Cookies(-journal)?|Login Data|browser-profile/|\.env(\..+)?|"
    r"credentials[^/]*|id_(rsa|ed25519|ecdsa)[^/]*|[^/]*\.(pem|key|p12|pfx|kdbx))$"
    r"|(^|/)browser-profile/"
)

PATTERNS = {
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "Canvas access token": r"\b\d{3,6}~[A-Za-z0-9]{60,}\b",
    "Canvas session cookie": r"(canvas_session|_legacy_normandy_session|_csrf_token|log_session_id)"
    r"[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9%+/=_.-]{20,}",
    "cookie dump value": r"\"value\"\s*:\s*\"[A-Za-z0-9%+/=_.-]{40,}\"",
    "JWT / OAuth token": r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]+",
    "GitHub token": r"\b(gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})",
    "Anthropic/OpenAI key": r"\bsk-(ant-)?[A-Za-z0-9_-]{32,}",
    "AWS key": r"\bAKIA[0-9A-Z]{16}\b",
    "Google API key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "password/secret assignment": r"(?i)\b(password|passwd|pwd|secret|api[_-]?key|access[_-]?token)\b"
    r"\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']",
}
RULES = [(name, re.compile(rx)) for name, rx in PATTERNS.items()]


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def scan_text(path, text):
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        if "secret-scan: allow" in line:
            continue
        hits += [f"{path}:{n}: {name}" for name, rx in RULES if rx.search(line)]
    return hits


def decode(data):
    return None if b"\0" in data else data.decode("utf-8", "replace")  # None = binary, skip


def items_staged():
    for path in git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z").decode().split("\0"):
        if path:
            yield path, decode(git("show", f":{path}"))


def items_tracked():
    for path in git("ls-files", "-z").decode().split("\0"):
        if path:
            try:
                with open(path, "rb") as f:
                    yield path, decode(f.read())
            except OSError:
                yield path, None


def items_log(log_args):
    """Added lines per file across the commits that git log selects."""
    path, lines = None, []
    for line in git("log", "-p", "--format=", "--no-color", "--no-ext-diff", *log_args).decode(
        "utf-8", "replace"
    ).splitlines():
        if line.startswith("+++ "):
            if path:
                yield path, "\n".join(lines)
            path, lines = line[6:] if line.startswith("+++ b/") else None, []
        elif path and line.startswith("+"):
            lines.append(line[1:])
    if path:
        yield path, "\n".join(lines)
    for p in git("log", "--name-only", "--format=", "--diff-filter=ACMR", *log_args).decode().split("\n"):
        if p:
            yield p, ""  # path check only


def self_test():
    fake = {  # built at runtime so this file never matches itself
        "private key": "-----BEGIN RSA " + "PRIVATE KEY-----",
        "Canvas access token": "1234~" + "a" * 64,
        "Canvas session cookie": "canvas_session=" + "Ab9" * 10,
        "cookie dump value": '"value": "' + "x" * 48 + '"',
        "JWT / OAuth token": "eyJ" + "a" * 12 + ".eyJ" + "b" * 12 + ".sig",
        "GitHub token": "ghp_" + "A" * 36,
        "Anthropic/OpenAI key": "sk-ant-" + "k" * 40,
        "AWS key": "AKIA" + "Q" * 16,
        "Google API key": "AIza" + "z" * 35,
        "Slack token": "xoxb-" + "1" * 12,
        "password/secret assignment": 'password = "' + "hunter2hunter2" + '"',
    }
    for name, sample in fake.items():
        assert any(n.endswith(name) for n in scan_text("t", sample)), f"{name} not caught"
    clean = 'The X-CSRF-Token header is the URL-decoded _csrf_token cookie.\nCOOKIES = DATA / "cookies.json"'
    assert scan_text("t", clean) == [], scan_text("t", clean)
    assert scan_text("t", fake["AWS key"] + "  # secret-scan: allow") == []
    for bad in ("cookies.json", "x/browser-profile/Default/Cookies", ".env", ".env.local", "id_rsa", "a.pem"):
        assert BAD_PATHS.search(bad), bad
    for ok in ("canvas_mcp.py", "skills/canvas/global/account.md", "README.md", ".gitignore"):
        assert not BAD_PATHS.search(ok), ok
    print("ok")


def main():
    args = sys.argv[1:]
    if args == ["--self-test"]:
        return self_test()
    items = items_staged() if args == ["--staged"] else items_log(args) if args else items_tracked()
    hits = []
    for path, text in items:
        if BAD_PATHS.search(path):
            hits.append(f"{path}: file must never be committed")
        if text:
            hits += scan_text(path, text)
    if hits:
        print("Secret check failed. Remove these, or mark a false positive with 'secret-scan: allow':",
              *sorted(set(hits)), sep="\n  ", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
