# Contribution rules

This file is the contribution guide for agents. Codex reads it because of the filename. Claude Code reads it through `CLAUDE.md`, which contains `@AGENTS.md`. Follow this file when someone says to upload, add, or share a skill, agent, hook, command, prompt, or MCP setup in the team repo.

Sort by what the file is, not by who wrote it. Split by tool only when Claude Code and Codex need different files. Do not create a folder per person. Put the GitHub handle in `owner`.

## Routing

| You're contributing… | Put it in | Format |
| --- | --- | --- |
| A skill (`SKILL.md` folder) | `skills/<name>/` | Copy as-is, add the header fields |
| A Claude subagent (`~/.claude/agents/*.md`) | `claude-code/agents/` | `.md` |
| A Codex agent (`*.toml`) | `codex/agents/` | `.toml` |
| A hook | `<tool>/hooks/<name>/` | Script + settings snippet + README |
| A slash command or prompt | `claude-code/commands/` or `codex/prompts/` | `.md` |
| A Claude instruction snippet | `claude-code/instructions/` | `.md` |
| A Codex config snippet | `codex/config/` | `.toml` |
| An MCP server | `mcp/<name>.md` | Setup steps, key names only |

`<tool>` is `claude-code` or `codex`. A skill that both tools can run stays in `skills/`. Do not copy it into both tool folders.

## Header

Every skill, agent, command, prompt, hook, instruction, config snippet, and MCP note starts with the same fields. In Markdown this is YAML frontmatter. In TOML these are top-level keys.

```yaml
---
name: pr-review-checklist
description: Use when reviewing a pull request against the team checklist
owner: your-github-handle
tools: [claude-code, codex]
status: experimental
requires: [gh, python3]
---
```

- `name` is kebab-case, unique in the repo, and matches the folder or file name.
- `description` starts with `Use when` and says when to use it.
- `owner` is a GitHub handle.
- `tools` is `claude-code`, `codex`, or both. An item under `claude-code/` lists only `claude-code`. An item under `codex/` lists only `codex`.
- `status` is `experimental`, `stable`, or `deprecated`. Anything new is `experimental` until a second person has used it.
- `requires` lists CLIs, MCP servers, and environment variable names. Never values.

## Steps

1. Search `CATALOG.md` for a similar item. If one exists, update that item instead of adding a second copy.
2. Copy the source into the path from the routing table. Leave the teammate's live copy in place.
3. Strip secrets, tokens, `.env` files, personal memory, session history, and customer data. Rewrite a home-directory path to `~` or `$HOME`.
4. Add the header. Set `status` to `experimental` unless the catalog entry you are updating is already `stable`.
5. Run `python scripts/validate.py` and fix every failure.
6. Open a pull request from branch `add/<type>-<name>` (for example `add/skill-pr-review-checklist`). Request one reviewer. Do not push to `main`.

`<type>` is the catalog type: `skill`, `claude-agent`, `claude-command`, `claude-hook`, `claude-instruction`, `codex-agent`, `codex-prompt`, `codex-hook`, `codex-config`, or `mcp`.

The installed skill `skills/contribute-to-team-harness/` follows this file. Prefer that skill when a teammate asks to upload something.

## What CI rejects

`scripts/validate.py` runs on every pull request.

1. The file is in the folder its type belongs in, and the folder or file name matches `name`.
2. The header is complete and `name` is not already used.
3. No secrets: a secret scan, plus no tokens or `.env` files.
4. No machine-specific paths. Use `~` or `$HOME`.
5. No personal memory, session history, or company customer data.
6. Contributions come in as pull requests, never pushed straight to `main`, with one reviewer. The script checks the files. Branch protection and review enforce the pull request.
