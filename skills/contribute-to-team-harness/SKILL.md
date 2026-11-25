---
name: contribute-to-team-harness
description: Use when a teammate asks to upload a local skill, agent, hook, command, prompt, or MCP setup into the team harness repo.
owner: BarBettash-Deloitte
tools: [claude-code, codex]
status: experimental
requires: [git, python3, gh]
---

# Contribute to the team harness

Upload one local item into the team harness repository. Follow `AGENTS.md` in the repo root. This skill is the same procedure, so it still works after it is linked into `~/.claude/skills/` or `~/.codex/skills/`.

Do the work in a checkout of `https://github.com/BarBettash-Deloitte/deloitte-innovation-enterprise-ai-harness`. If the checkout is missing, clone it. Do not push to `main`.

## Find the item

Use the path the teammate gave. If they only gave a name, search these places:

- `~/.claude/skills/<name>/SKILL.md`
- `~/.codex/skills/<name>/SKILL.md`
- `~/.claude/agents/<name>.md`
- `~/.codex/agents/<name>.toml`
- `~/.claude/commands/<name>.md`
- `~/.codex/prompts/<name>.md`
- `~/.claude/hooks/<name>/`
- `~/.codex/hooks/<name>/`

Read the file before copying it. If several items match, ask which one to upload. If none match, stop and ask for the path.

## Place it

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

Search `CATALOG.md` for the same name or a clearly similar job. If one exists, update that item. Do not create a second copy under a person's name.

Copy the source. Do not move or delete the teammate's installed copy. A shared skill stays only in `skills/<name>/`. Copy `scripts/` and `references/` with the skill when they are part of it. A hook directory needs the script, a settings snippet, and a `README.md`.

## Clean it

Remove anything that must not be shared:

- Secret values, access tokens, `.env` files, key files, and credential files. `requires` may name an environment variable. It must not contain the value.
- Personal memory, session history, and company customer data.
- A home-directory path. Rewrite it to `~` or `$HOME`.

MCP notes describe setup for each tool and name the keys the user must set locally. Do not paste a key, a connection string, or a tenant-specific secret.

## Header

Add the header if it is missing. Keep an existing field when it is already correct.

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

Set `name` to kebab-case and make the folder or file name match it. Set `description` so it starts with `Use when`. Set `owner` to the teammate's GitHub handle. Set `tools` from where it was found and where it was tested. Items under `claude-code/` list only `claude-code`. Items under `codex/` list only `codex`. Set `status` to `experimental` on a new item.

## Validate and open the pull request

From the repo root:

```bash
python scripts/validate.py
```

Fix every failure. When the catalog check fails, run `python scripts/validate.py --write-catalog` and include the updated `CATALOG.md`.

Then:

```bash
git checkout -b add/<type>-<name>
git add <the item path> CATALOG.md
git commit
gh pr create --base main --title "Add <name>" --body "Uploaded <name> via contribute-to-team-harness."
```

`<type>` is `skill`, `claude-agent`, `claude-command`, `claude-hook`, `claude-instruction`, `codex-agent`, `codex-prompt`, `codex-hook`, `codex-config`, or `mcp`.

Request one reviewer. Stop after the pull request URL is printed. Do not merge it, and do not push the commit to `main`.
