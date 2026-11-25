---
name: your-hook-name
description: Use when <the event this hook should handle>
owner: your-github-handle
tools: [claude-code]
status: experimental
requires: []
---

# Your hook name

Copy this folder to `claude-code/hooks/<name>/` or `codex/hooks/<name>/`.

- Change `tools` to `[claude-code]` or `[codex]` so it matches that folder.
- Keep `hook.sh` as the command the tool runs.
- Merge `settings.snippet.json` into the tool's settings. For Codex, rewrite the snippet as a `config.toml` fragment and put that fragment in the folder.
- Replace this body with what the hook checks and what it must never change.
