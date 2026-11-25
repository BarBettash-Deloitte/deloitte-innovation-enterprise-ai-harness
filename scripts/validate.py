#!/usr/bin/env python3
"""Check harness items: placement, frontmatter, unique names, secrets, paths."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FIELDS = ("name", "description", "owner", "tools", "status", "requires")
STATUSES = {"experimental", "stable", "deprecated"}
TOOL_NAMES = {"claude-code", "codex"}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
OWNER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})$")
REQUIRE_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9._+-]*$")
USE_WHEN_RE = re.compile(r"^Use when\b")

SECRET_RES = [
    re.compile("gh" + r"p_[A-Za-z0-9]{20,}"),
    re.compile("github_" + r"pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-(?:proj-|ant-)?[A-Za-z0-9]{20,}"),
    re.compile("xox" + r"[baprs]-[A-Za-z0-9-]{10,}"),
    re.compile("AKIA" + r"[0-9A-Z]{16}"),
    re.compile(
        "-----BEGIN " + "(?:RSA |OPENSSH |EC )?" + "PRIVATE KEY-----"
    ),
    re.compile(
        r"(?i)\b(?:api[_-]?key|client[_-]?secret|password|access[_-]?token)\b"
        r"\s*[:=]\s*['\"][^'\"]{8,}['\"]"
    ),
]
HOME_PATH_RE = re.compile(
    r"(?:(?<![A-Za-z0-9])/(?:Users|home)/[A-Za-z0-9._-]+)"
    r"|(?:[A-Za-z]:\\Users\\[^\s\\]+)"
)

FORBIDDEN_FILENAMES = {
    ".env",
    "credentials.json",
    "id_rsa",
    "id_ed25519",
    "memory.md",
}
FORBIDDEN_SUFFIXES = {".pem", ".p12", ".pfx", ".key"}
PERSONAL_DIRS = {"session-history", "transcripts", "customer-data", "memories"}

ALLOWED_ROOT = {
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    "CATALOG.md",
    ".gitignore",
    ".gitattributes",
    "skills",
    "claude-code",
    "codex",
    "mcp",
    "templates",
    "scripts",
    ".github",
}
REQUIRED_PATHS = [
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    "CATALOG.md",
    "scripts/validate.py",
    "scripts/install.sh",
    "skills",
    "claude-code/agents",
    "claude-code/commands",
    "claude-code/hooks",
    "claude-code/instructions",
    "codex/agents",
    "codex/prompts",
    "codex/hooks",
    "codex/config",
    "mcp",
    "templates/skill/SKILL.md",
    "templates/claude-agent.md",
    "templates/codex-agent.toml",
    "templates/hook/README.md",
    "templates/hook/hook.sh",
    "templates/hook/settings.snippet.json",
]
SKIP_CONTENT = {Path("scripts/validate.py")}
TOOL_LOCK = {
    "skill": None,
    "mcp": None,
    "claude-agent": frozenset({"claude-code"}),
    "claude-command": frozenset({"claude-code"}),
    "claude-instruction": frozenset({"claude-code"}),
    "claude-hook": frozenset({"claude-code"}),
    "codex-agent": frozenset({"codex"}),
    "codex-prompt": frozenset({"codex"}),
    "codex-hook": frozenset({"codex"}),
    "codex-config": frozenset({"codex"}),
}


@dataclass
class Item:
    path: Path
    kind: str
    expected_name: str
    name: str
    description: str
    owner: str
    tools: list[str]
    status: str


def rel(path: Path) -> Path:
    return path.relative_to(ROOT)


def display(path: Path) -> str:
    return rel(path).as_posix()


def unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_value(raw: str):
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        if not inner:
            return []
        return [unquote(part.strip()) for part in inner.split(",")]
    return unquote(raw)


def parse_mapping(block: str, separator: str) -> dict:
    data: dict = {}
    for lineno, line in enumerate(block.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if separator not in line:
            raise ValueError(f"line {lineno}: expected a {separator!r} field")
        key, raw_value = line.split(separator, 1)
        key = key.strip()
        if not key or any(ch.isspace() for ch in key):
            raise ValueError(f"line {lineno}: invalid field name")
        if key in data:
            raise ValueError(f"duplicate field {key}")
        data[key] = parse_value(raw_value.strip())
    return data


def parse_markdown(text: str) -> dict:
    if not text.startswith("---\n"):
        raise ValueError("missing opening frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise ValueError("missing closing frontmatter")
    return parse_mapping(text[4:end], ":")


def parse_toml_header(text: str) -> dict:
    data: dict = {}
    for lineno, line in enumerate(text.splitlines(), start=1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith(" ") or line.startswith("\t") or line.startswith("["):
            continue
        if "=" not in line:
            continue
        key, raw_value = line.split("=", 1)
        key = key.strip()
        if key not in REQUIRED_FIELDS:
            continue
        if key in data:
            raise ValueError(f"line {lineno}: duplicate field {key}")
        data[key] = parse_value(raw_value.strip())
    return data


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeError as exc:
        raise ValueError(f"file is not UTF-8 text: {exc}") from exc


def check_names(path: Path, errors: list[str]) -> None:
    name = path.name
    lowered = name.lower()
    if lowered in FORBIDDEN_FILENAMES or name.startswith(".env"):
        errors.append(f"{display(path)}: secret or personal file name is not allowed")
    if path.suffix.lower() in FORBIDDEN_SUFFIXES:
        errors.append(f"{display(path)}: secret file type is not allowed")
    if lowered.endswith(".session.json"):
        errors.append(f"{display(path)}: session history is not allowed")
    for part in rel(path).parts:
        if part.lower() in PERSONAL_DIRS:
            errors.append(f"{display(path)}: personal or customer data path is not allowed")
            break


def check_content(path: Path, errors: list[str]) -> None:
    if rel(path) in SKIP_CONTENT:
        return
    try:
        text = read_text(path)
    except ValueError as exc:
        errors.append(f"{display(path)}: {exc}")
        return
    for pattern in SECRET_RES:
        if pattern.search(text):
            errors.append(f"{display(path)}: possible secret matched {pattern.pattern}")
            break
    if HOME_PATH_RE.search(text):
        errors.append(
            f"{display(path)}: machine-specific home path; use ~ or $HOME"
        )


def list_files(directory: Path) -> list[Path]:
    if not directory.exists():
        return []
    return sorted(path for path in directory.iterdir() if path.name != ".gitkeep")


def require_flat(directory: Path, suffix: str, errors: list[str]) -> list[Path]:
    found: list[Path] = []
    for path in list_files(directory):
        if path.is_dir() or path.suffix != suffix:
            errors.append(
                f"{display(path)}: {display(directory)} only holds {suffix} files"
            )
            continue
        found.append(path)
    return found


def require_hook_dirs(directory: Path, errors: list[str]) -> list[Path]:
    found: list[Path] = []
    for path in list_files(directory):
        if not path.is_dir():
            errors.append(f"{display(path)}: hooks only hold a folder per hook")
            continue
        readme = path / "README.md"
        if not readme.is_file():
            errors.append(f"{display(path)}: hook folder needs a README.md")
            continue
        found.append(readme)
    return found


def skill_files(errors: list[str]) -> list[tuple[Path, str]]:
    skills = ROOT / "skills"
    found: list[tuple[Path, str]] = []
    for path in list_files(skills):
        if not path.is_dir():
            errors.append(f"{display(path)}: skills only hold a folder per skill")
            continue
        skill_md = path / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{display(path)}: skill folder needs SKILL.md")
            continue
        for file in path.rglob("*"):
            if not file.is_file():
                continue
            parts = file.relative_to(path).parts
            if parts == ("SKILL.md",) or parts[0] in {"scripts", "references"}:
                continue
            errors.append(
                f"{display(file)}: skill files belong in SKILL.md, scripts/, or references/"
            )
        found.append((skill_md, path.name))
    return found


def collect_sources(errors: list[str]) -> list[tuple[Path, str, str]]:
    sources: list[tuple[Path, str, str]] = []
    for path, folder_name in skill_files(errors):
        sources.append((path, "skill", folder_name))
    for path in require_flat(ROOT / "claude-code" / "agents", ".md", errors):
        sources.append((path, "claude-agent", path.stem))
    for path in require_flat(ROOT / "claude-code" / "commands", ".md", errors):
        sources.append((path, "claude-command", path.stem))
    for path in require_flat(ROOT / "claude-code" / "instructions", ".md", errors):
        sources.append((path, "claude-instruction", path.stem))
    for path in require_hook_dirs(ROOT / "claude-code" / "hooks", errors):
        sources.append((path, "claude-hook", path.parent.name))
    for path in require_flat(ROOT / "codex" / "agents", ".toml", errors):
        sources.append((path, "codex-agent", path.stem))
    for path in require_flat(ROOT / "codex" / "prompts", ".md", errors):
        sources.append((path, "codex-prompt", path.stem))
    for path in require_hook_dirs(ROOT / "codex" / "hooks", errors):
        sources.append((path, "codex-hook", path.parent.name))
    for path in require_flat(ROOT / "codex" / "config", ".toml", errors):
        sources.append((path, "codex-config", path.stem))
    for path in require_flat(ROOT / "mcp", ".md", errors):
        sources.append((path, "mcp", path.stem))
    return sources


def load_item(path: Path, kind: str, expected_name: str, errors: list[str]) -> Item | None:
    try:
        text = read_text(path)
        header = parse_toml_header(text) if path.suffix == ".toml" else parse_markdown(text)
    except ValueError as exc:
        errors.append(f"{display(path)}: {exc}")
        return None

    missing = [field for field in REQUIRED_FIELDS if field not in header]
    if missing:
        errors.append(f"{display(path)}: missing header field(s): {', '.join(missing)}")
        return None

    name = header["name"]
    description = header["description"]
    owner = header["owner"]
    tools = header["tools"]
    status = header["status"]
    requires = header["requires"]

    if not isinstance(name, str) or not NAME_RE.fullmatch(name):
        errors.append(f"{display(path)}: name must be kebab-case")
    elif name != expected_name:
        errors.append(
            f"{display(path)}: name {name!r} does not match {expected_name!r}"
        )
    if not isinstance(description, str) or not USE_WHEN_RE.match(description):
        errors.append(f"{display(path)}: description must start with 'Use when'")
    elif "|" in description or "\n" in description:
        errors.append(f"{display(path)}: description must be one line without '|'")
    if not isinstance(owner, str) or not OWNER_RE.fullmatch(owner):
        errors.append(f"{display(path)}: owner must be a GitHub handle")
    if not isinstance(tools, list) or not tools or not all(isinstance(t, str) for t in tools):
        errors.append(f"{display(path)}: tools must be a non-empty list")
        tool_set: set[str] = set()
    else:
        tool_set = set(tools)
        unknown = tool_set - TOOL_NAMES
        if unknown or len(tool_set) != len(tools):
            errors.append(f"{display(path)}: tools must be claude-code, codex, or both")
        locked = TOOL_LOCK[kind]
        if locked is not None and tool_set != set(locked):
            only = ", ".join(sorted(locked))
            errors.append(f"{display(path)}: {kind} must set tools to [{only}]")
    if status not in STATUSES:
        errors.append(
            f"{display(path)}: status must be experimental, stable, or deprecated"
        )
    if not isinstance(requires, list) or not all(isinstance(entry, str) for entry in requires):
        errors.append(f"{display(path)}: requires must be a list of names")
    else:
        for entry in requires:
            if not REQUIRE_RE.fullmatch(entry):
                errors.append(
                    f"{display(path)}: requires entry {entry!r} must be a name, not a value or path"
                )

    if any(not isinstance(header[field], str) for field in ("name", "description", "owner", "status")):
        return None
    if not isinstance(tools, list):
        return None
    return Item(
        path=path,
        kind=kind,
        expected_name=expected_name,
        name=name if isinstance(name, str) else "",
        description=description if isinstance(description, str) else "",
        owner=owner if isinstance(owner, str) else "",
        tools=tools if isinstance(tools, list) else [],
        status=status if isinstance(status, str) else "",
    )


def render_catalog(items: list[Item]) -> str:
    lines = [
        "# Catalog",
        "",
        "Generated by `python scripts/validate.py --write-catalog`. Do not edit by hand.",
        "",
        "| Name | Type | Description | Owner | Tools | Status | Path |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for item in sorted(items, key=lambda entry: entry.name):
        tools = ", ".join(item.tools)
        lines.append(
            f"| {item.name} | {item.kind} | {item.description} | {item.owner} "
            f"| {tools} | {item.status} | `{display(item.path)}` |"
        )
    lines.append("")
    return "\n".join(lines)


def check_named_children(directory: Path, allowed: set[str], errors: list[str]) -> None:
    if not directory.is_dir():
        return
    for path in directory.iterdir():
        if path.name not in allowed:
            errors.append(f"{display(path)}: unexpected entry in {display(directory)}")


def check_layout(errors: list[str]) -> None:
    for name in sorted(path.name for path in ROOT.iterdir() if path.name != ".git"):
        if name not in ALLOWED_ROOT:
            errors.append(f"{name}: unexpected repo root entry; there is no per-person folder")
    check_named_children(
        ROOT / "claude-code",
        {"agents", "commands", "hooks", "instructions"},
        errors,
    )
    check_named_children(
        ROOT / "codex",
        {"agents", "prompts", "hooks", "config"},
        errors,
    )
    for required in REQUIRED_PATHS:
        if not (ROOT / required).exists():
            errors.append(f"{required}: required path is missing")
    claude = ROOT / "CLAUDE.md"
    if claude.is_file():
        text = read_text(claude).strip()
        if text != "@AGENTS.md":
            errors.append("CLAUDE.md: must contain only @AGENTS.md")


def check_hygiene(errors: list[str]) -> None:
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.relative_to(ROOT).parts:
            continue
        check_names(path, errors)
        check_content(path, errors)


def validate() -> tuple[list[str], list[Item]]:
    errors: list[str] = []
    check_layout(errors)
    items: list[Item] = []
    seen: dict[str, Path] = {}
    for path, kind, expected_name in collect_sources(errors):
        item = load_item(path, kind, expected_name, errors)
        if item is None or not item.name:
            continue
        if item.name in seen:
            errors.append(
                f"{display(path)}: name {item.name} is already used by {display(seen[item.name])}"
            )
            continue
        seen[item.name] = path
        items.append(item)
    check_hygiene(errors)
    return errors, items


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Validate the team AI harness.")
    parser.add_argument(
        "--write-catalog",
        action="store_true",
        help="Rewrite CATALOG.md from the items in the repo.",
    )
    args = parser.parse_args(argv)
    errors, items = validate()
    catalog = render_catalog(items)
    catalog_path = ROOT / "CATALOG.md"
    if args.write_catalog and not errors:
        catalog_path.write_text(catalog, encoding="utf-8", newline="\n")
    elif catalog_path.is_file():
        current = read_text(catalog_path)
        if current != catalog and not errors:
            errors.append("CATALOG.md is out of date. Run: python scripts/validate.py --write-catalog")
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"validated {len(items)} item(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
