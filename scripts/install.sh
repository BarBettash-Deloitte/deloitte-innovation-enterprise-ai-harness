#!/usr/bin/env bash
# Link one harness item into the local Claude Code and/or Codex directories.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
NAME="${1:-}"

if [[ -z "$NAME" ]]; then
  echo "usage: scripts/install.sh <item-name>" >&2
  exit 2
fi

if [[ ! "$NAME" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
  echo "name must be kebab-case: $NAME" >&2
  exit 2
fi

link() {
  local src="$1"
  local dest="$2"
  mkdir -p "$(dirname "$dest")"
  ln -sfn "$src" "$dest"
  echo "linked $dest -> $src"
}

tools_of() {
  local file="$1"
  local line
  line="$(grep -E '^tools[[:space:]]*[:=]' "$file" | head -n 1 || true)"
  if [[ -z "$line" ]]; then
    echo "missing tools field in $file" >&2
    exit 1
  fi
  printf '%s\n' "$line"
}

wants() {
  local tools="$1"
  local tool="$2"
  [[ "$tools" == *"$tool"* ]]
}

matches=()
if [[ -f "$ROOT/skills/$NAME/SKILL.md" ]]; then
  matches+=("skill|$ROOT/skills/$NAME|$ROOT/skills/$NAME/SKILL.md")
fi
if [[ -f "$ROOT/claude-code/agents/$NAME.md" ]]; then
  matches+=("claude-agent|$ROOT/claude-code/agents/$NAME.md|$ROOT/claude-code/agents/$NAME.md")
fi
if [[ -f "$ROOT/claude-code/commands/$NAME.md" ]]; then
  matches+=("claude-command|$ROOT/claude-code/commands/$NAME.md|$ROOT/claude-code/commands/$NAME.md")
fi
if [[ -f "$ROOT/claude-code/instructions/$NAME.md" ]]; then
  matches+=("claude-instruction|$ROOT/claude-code/instructions/$NAME.md|$ROOT/claude-code/instructions/$NAME.md")
fi
if [[ -f "$ROOT/claude-code/hooks/$NAME/README.md" ]]; then
  matches+=("claude-hook|$ROOT/claude-code/hooks/$NAME|$ROOT/claude-code/hooks/$NAME/README.md")
fi
if [[ -f "$ROOT/codex/agents/$NAME.toml" ]]; then
  matches+=("codex-agent|$ROOT/codex/agents/$NAME.toml|$ROOT/codex/agents/$NAME.toml")
fi
if [[ -f "$ROOT/codex/prompts/$NAME.md" ]]; then
  matches+=("codex-prompt|$ROOT/codex/prompts/$NAME.md|$ROOT/codex/prompts/$NAME.md")
fi
if [[ -f "$ROOT/codex/hooks/$NAME/README.md" ]]; then
  matches+=("codex-hook|$ROOT/codex/hooks/$NAME|$ROOT/codex/hooks/$NAME/README.md")
fi
if [[ -f "$ROOT/codex/config/$NAME.toml" ]]; then
  matches+=("codex-config|$ROOT/codex/config/$NAME.toml|$ROOT/codex/config/$NAME.toml")
fi
if [[ -f "$ROOT/mcp/$NAME.md" ]]; then
  matches+=("mcp|$ROOT/mcp/$NAME.md|$ROOT/mcp/$NAME.md")
fi

if [[ "${#matches[@]}" -eq 0 ]]; then
  echo "no item named $NAME. Names are listed in CATALOG.md." >&2
  exit 1
fi
if [[ "${#matches[@]}" -ne 1 ]]; then
  echo "more than one item is named $NAME" >&2
  exit 1
fi

IFS='|' read -r kind src header <<< "${matches[0]}"
tools="$(tools_of "$header")"

case "$kind" in
  skill)
    if wants "$tools" "claude-code"; then
      link "$src" "$HOME/.claude/skills/$NAME"
    fi
    if wants "$tools" "codex"; then
      link "$src" "$HOME/.codex/skills/$NAME"
    fi
    ;;
  claude-agent)
    link "$src" "$HOME/.claude/agents/$NAME.md"
    ;;
  claude-command)
    link "$src" "$HOME/.claude/commands/$NAME.md"
    ;;
  claude-instruction)
    link "$src" "$HOME/.claude/instructions/$NAME.md"
    echo "Linked the snippet. Merge it into CLAUDE.md only if you want it in every session."
    ;;
  claude-hook)
    link "$src" "$HOME/.claude/hooks/$NAME"
    echo "Merge the settings snippet in that folder into Claude Code settings."
    ;;
  codex-agent)
    link "$src" "$HOME/.codex/agents/$NAME.toml"
    ;;
  codex-prompt)
    link "$src" "$HOME/.codex/prompts/$NAME.md"
    ;;
  codex-hook)
    link "$src" "$HOME/.codex/hooks/$NAME"
    echo "Merge the settings snippet in that folder into Codex config."
    ;;
  codex-config)
    echo "Config snippets are not applied automatically."
    echo "Merge $src into \$HOME/.codex/config.toml"
    ;;
  mcp)
    echo "MCP setup stays a document so keys are not written for you."
    echo "Follow $src and set secrets in your own environment."
    ;;
  *)
    echo "do not know how to install $kind" >&2
    exit 1
    ;;
esac
