# Team AI harness

Shared skills, agents, hooks, and setup notes for Claude Code and Codex. Files are sorted by **what they are**, not by who wrote them. A tool gets its own folder only when Claude Code and Codex need different file formats.

## Layout

```text
team-ai-harness/
├── README.md            ← for humans: what's here, how to install, how to contribute
├── AGENTS.md            ← for agents: the contribution rules (Codex reads this name)
├── CLAUDE.md            ← one line: @AGENTS.md  (Claude Code reads this name)
├── CATALOG.md           ← generated table: every item, one line each
│
├── skills/              ← SHARED. A SKILL.md works in both Claude Code and Codex
│   └── <skill-name>/
│       ├── SKILL.md
│       ├── scripts/      (optional)
│       └── references/   (optional)
│
├── claude-code/         ← only things that work in Claude Code alone
│   ├── agents/<name>.md          (subagent: markdown + frontmatter)
│   ├── commands/<name>.md        (slash commands)
│   ├── hooks/<name>/             (script + settings.json snippet + README)
│   └── instructions/<topic>.md   (CLAUDE.md snippets worth copying)
│
├── codex/               ← only things that work in Codex alone
│   ├── agents/<name>.toml        (Codex agents are TOML, not markdown)
│   ├── prompts/<name>.md
│   ├── hooks/<name>/
│   └── config/<topic>.toml       (config.toml snippets)
│
├── mcp/<server-name>.md ← how to set up an MCP server for each tool, with no keys
├── templates/           ← blank skill / agent / hook to copy
└── scripts/
    ├── validate.py      ← CI runs it: frontmatter, placement, names, no secrets
    └── install.sh       ← links the items you pick into ~/.claude / ~/.codex
```

## Why it's shaped this way

Skills sit at the top level. Claude Code and Codex read the same `SKILL.md` format, so a skill under `claude-code/` would be copied twice and drift.

Agents, hooks, and config sit in per-tool folders. The formats are actually different: Markdown versus TOML, `settings.json` versus `config.toml`.

`CLAUDE.md` only imports `AGENTS.md`. Both tools follow one set of rules, and only one file needs editing.

There are no per-person folders. The author goes in the `owner` field inside the file. That avoids `dana/skills/pr-review` sitting next to `yossi/skills/pr-review`.

## Install

Clone the repo and link one item by name. Links point at this checkout, so a later `git pull` updates what you already installed.

```bash
git clone https://github.com/BarBettash-Deloitte/deloitte-innovation-enterprise-ai-harness.git
cd deloitte-innovation-enterprise-ai-harness
./scripts/install.sh contribute-to-team-harness
```

On Windows, run that from Git Bash. The script links a shared skill into both `~/.claude/skills/` and `~/.codex/skills/`. A Claude-only or Codex-only item is linked into that tool's directory. Instruction snippets, config snippets, and MCP notes are printed for you to copy. They are not written over your local config, and they never contain key values.

Install `skills/contribute-to-team-harness` once. After that, "upload this skill to the team repo" is enough. The skill reads `AGENTS.md`, places the file, and opens a pull request.

A Claude Code plugin marketplace can wait until the catalog has about 15–20 items. Before that it is extra structure with nothing to fill it.

## Contribute

Read [AGENTS.md](AGENTS.md) and start from [templates/](templates/). Every skill and agent begins with this header:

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

`description` says when to use the item. That is what makes an agent pick it up. `requires` lists CLIs, MCP servers, and environment variable **names**, never values. New items stay `experimental` until a second person has used them.

`scripts/validate.py` runs in CI on every pull request. It checks placement, the header, unique names, secrets, `.env` files, and machine-specific paths. Changes land as a pull request from `add/<type>-<name>` with one reviewer. Do not push straight to `main`.

## Defaults

- One shared `skills/` folder, not a copy per tool.
- `status: experimental` on anything new, until a second person has used it.
- Pull requests with one reviewer. No direct pushes to `main`.
