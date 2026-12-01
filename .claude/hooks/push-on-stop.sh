#!/usr/bin/env bash
# Claude Code Stop hook: if this repo has uncommitted or unpushed work, send Claude back to commit
# and push before it stops. Also turns on the secret-scanning git hooks in .githooks/.
[[ $(jq -r '.stop_hook_active // false') == true ]] && exit 0  # already sent back once; never loop
cd "${CLAUDE_PROJECT_DIR:-.}" && git rev-parse --git-dir >/dev/null 2>&1 || exit 0
[[ $(git config core.hooksPath) == .githooks ]] || git config core.hooksPath .githooks
dirty=$(git status --porcelain)
ahead=$(git rev-list --count '@{u}..HEAD' 2>/dev/null || echo 0)
[[ -z $dirty && $ahead == 0 ]] && exit 0
jq -n '{decision: "block", reason: "This repo has uncommitted or unpushed changes. Commit them now (format type(scope): description, no AI attribution) and git push. The git hooks scan for credentials: if one blocks, remove the secret and never use --no-verify."}'
