#!/usr/bin/env python3

from argparse import ArgumentParser
from pathlib import Path
import json
import re
import sys


REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS = REPO_ROOT / "skills"
INDEX = REPO_ROOT / "skills-index.json"
CONFIG_EXAMPLE = REPO_ROOT / "config.example.md"
SETUP = SKILLS / "setup-pstack" / "SKILL.md"
EXPECTED_SKILLS = 59
EFFORTS = {"low", "high", "max"}

FORBIDDEN = {
    ".cursor/": "Cursor filesystem path",
    ".cursor-plugin/": "Cursor plugin path",
    "~/.cursor/": "Cursor user path",
    "pstack-models.mdc": "Cursor model rule",
    "`/loop`": "Cursor loop command",
    "/deslop": "Cursor-only cleanup skill",
    "cursor-team-kit": "Cursor-only plugin dependency",
    "subagent_type": "Cursor subagent type",
    "run_in_background": "Cursor Task option",
    "environment: \"cloud\"": "Cursor cloud environment",
    "agent-transcripts": "Cursor transcript layout",
    "@cursor-skill/": "Cursor package namespace",
    "Task tool": "Cursor Task tool",
    "`Task`": "Cursor Task call",
    "AskQuestion": "Cursor AskQuestion tool",
    "generalPurpose": "Cursor agent type",
    "Devin": "Devin leftover",
    ".devin/": "Devin filesystem path",
    "~/.config/devin": "Devin configuration path",
    "pstack-astra": "Devin model profile",
    "sessions.db": "Devin session database",
    "read_subagent": "Devin subagent read tool",
    "run_subagent": "Devin subagent tool",
    "is_background": "Devin subagent option",
    "skill-creator": "Cursor skill authoring skill",
    "create-skill": "Cursor skill authoring skill",
    ".codex/": "Codex filesystem path",
    "Codex": "Codex leftover",
    "Claude Code": "Claude Code leftover",
    "playwright, chrome-devtools": "hard-coded browser MCP",
}

FOREIGN_MODEL = re.compile(r"\b(?:claude|gpt|gemini|fable|grok)-[a-z0-9][a-z0-9.-]*\b", re.I)
ROUTE_REFERENCE = re.compile(r"model route `([^`]+)`")


def parse_args():
    parser = ArgumentParser()
    parser.add_argument("--skills-root", type=Path, default=SKILLS)
    parser.add_argument("--config", type=Path, default=CONFIG_EXAMPLE)
    return parser.parse_args()


def unquote(raw: str) -> str:
    value = raw.strip()
    if value.startswith('"') and value.endswith('"'):
        try:
            return json.loads(value.replace("\\'", "'"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid double-quoted value: {exc}") from exc
    if value.startswith("'") and value.endswith("'"):
        return value[1:-1].replace("''", "'")
    return value


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError("missing opening frontmatter delimiter")
    end = text.find("\n---\n", 4)
    if end < 0:
        raise ValueError("missing closing frontmatter delimiter")
    fields: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ": " not in line:
            raise ValueError(f"invalid frontmatter line: {line}")
        key, value = line.split(": ", 1)
        if key in fields:
            raise ValueError(f"duplicate frontmatter field: {key}")
        fields[key] = unquote(value)
    return fields, text[end + 5 :]


def section(text: str, heading: str) -> str:
    start = text.find(heading)
    if start < 0:
        raise ValueError(f"missing section: {heading}")
    start += len(heading)
    end = text.find("\n## ", start)
    return text[start : end if end >= 0 else len(text)]


def route_config(config_path: Path) -> tuple[dict[str, str], dict[str, list[str]], dict[str, int], list[str]]:
    errors: list[str] = []
    text = config_path.read_text()
    if "# defaults: 1" not in text:
        errors.append(f"{config_path}: missing '# defaults: 1'")
    if "# budget: large (max)" not in text:
        errors.append(f"{config_path}: missing '# budget: large (max)'")

    route = {}
    try:
        route_section = section(text, "## Route")
    except ValueError as exc:
        return route, {}, {}, [str(exc)]
    for line in route_section.splitlines():
        match = re.fullmatch(r"- (provider|model|name): (.+)", line.strip())
        if match:
            route[match.group(1)] = match.group(2)
    if set(route) != {"provider", "model", "name"}:
        errors.append(f"{config_path}: Route must set provider, model, and name")
    if route.get("model") != "deepseek-flash":
        errors.append(f"{config_path}: example route model must be deepseek-flash")
    if route.get("name") != "DeepSeek-V4.1-Flash":
        errors.append(f"{config_path}: example route name must be DeepSeek-V4.1-Flash")

    routes: dict[str, list[str]] = {}
    try:
        route_section = section(text, "## Model routes")
    except ValueError as exc:
        errors.append(str(exc))
        route_section = ""
    for line in route_section.splitlines():
        if not line.strip():
            continue
        match = re.fullmatch(r"- ([a-z][a-z0-9 -]*): (.+)", line)
        if not match:
            errors.append(f"{config_path}: invalid model-route line: {line}")
            continue
        role, raw = match.groups()
        if role in routes:
            errors.append(f"{config_path}: duplicate model route: {role}")
            continue
        values = [value.strip() for value in raw.split(",")]
        for value in values:
            if value != "inherit" and value not in EFFORTS:
                errors.append(f"{config_path}: invalid effort for {role}: {value}")
        routes[role] = values

    settings: dict[str, int] = {}
    try:
        policy = section(text, "## Runtime policy")
    except ValueError as exc:
        errors.append(str(exc))
        policy = ""
    for key in ("maximum parallel children", "default arena candidates", "default review panel"):
        match = re.search(rf"(?m)^- {re.escape(key)}: (\d+)$", policy)
        if not match:
            errors.append(f"{config_path}: missing runtime setting: {key}")
        else:
            settings[key] = int(match.group(1))
    if settings.get("default arena candidates") != len(routes.get("arena runners", [])):
        errors.append(f"{config_path}: default arena candidates must match arena runners seats")
    if settings.get("default review panel") != len(routes.get("interrogate reviewers", [])):
        errors.append(f"{config_path}: default review panel must match interrogate reviewers seats")
    if not routes.get("arena cross-judge pool"):
        errors.append(f"{config_path}: empty arena cross-judge pool")
    return route, routes, settings, errors


def main() -> int:
    args = parse_args()
    errors: list[str] = []
    index_entries = json.loads((REPO_ROOT / "skills-index.json").read_text())
    names = [entry["name"] for entry in index_entries]
    if len(names) != len(set(names)):
        errors.append("skills-index.json: duplicate names")
    if len(names) != EXPECTED_SKILLS:
        errors.append(f"skills-index.json: expected {EXPECTED_SKILLS} skills, found {len(names)}")

    actual = sorted(p.parent.name for p in args.skills_root.glob("*/SKILL.md"))
    if actual != sorted(names):
        errors.append("skills-index.json does not match the skill directories")
    for entry in index_entries:
        skill_file = REPO_ROOT / entry["path"]
        if not skill_file.is_file():
            errors.append(f"skills-index.json: missing {entry['path']}")

    route_references: set[str] = set()
    for name in names:
        folder = args.skills_root / name
        skill_file = folder / "SKILL.md"
        if not skill_file.is_file():
            errors.append(f"{name}: missing SKILL.md")
            continue
        text = skill_file.read_text()
        try:
            fields, _ = parse_frontmatter(text)
        except ValueError as exc:
            errors.append(f"{name}: {exc}")
            continue
        if set(fields) != {"name", "description"}:
            errors.append(f"{name}: frontmatter fields are {sorted(fields)}")
        if fields.get("name") != name:
            errors.append(f"{name}: frontmatter name is {fields.get('name')!r}")
        if not fields.get("description"):
            errors.append(f"{name}: empty description")
        entry = next(entry for entry in index_entries if entry["name"] == name)
        if entry["description"] != fields["description"]:
            errors.append(f"{name}: skills-index.json description is stale")

        for path in folder.rglob("*"):
            parts = set(path.relative_to(folder).parts)
            if {"node_modules", "__pycache__"} & parts:
                continue
            if not path.is_file() or path.suffix not in {".md", ".ts", ".js", ".mjs", ".json", ".sh"}:
                continue
            contents = path.read_text()
            route_references.update(ROUTE_REFERENCE.findall(contents))
            for token, reason in FORBIDDEN.items():
                if token in contents:
                    errors.append(f"{path}: {reason}: {token}")
            if re.search(r"\bAstra\b", contents):
                errors.append(f"{path}: Devin model name: Astra")
            if re.search(r"(?m)^(<<<<<<<|=======|>>>>>>>)", contents):
                errors.append(f"{path}: unresolved merge conflict")
            for model in FOREIGN_MODEL.findall(contents):
                errors.append(f"{path}: pinned foreign model: {model}")
            if path.suffix != ".md":
                continue
            for target in re.findall(r"\]\(([^)]+)\)", contents):
                if "://" in target or target.startswith("#"):
                    continue
                target_path = target.split("#", 1)[0]
                if not target_path:
                    continue
                if not (path.parent / target_path).exists():
                    errors.append(f"{path}: missing Markdown target {target}")
            for match in re.finditer(r"(?:references|playbooks)/[A-Za-z0-9_.\-/]+", contents):
                relative = match.group(0).rstrip(".,:;)")
                if not (folder / relative).exists():
                    errors.append(f"{path}: missing referenced path {relative}")

    setup_text = SETUP.read_text() if SETUP.is_file() else ""
    example = re.search(r"```md\n(.*?)\n```", setup_text, re.S)
    if not example or example.group(1).strip() != args.config.read_text().strip():
        errors.append("setup-pstack: configuration example differs from config.example.md")
    if "~/.dsh/pstack/config.md" not in setup_text:
        errors.append("setup-pstack: must name ~/.dsh/pstack/config.md")
    if "list_subagent_models" not in setup_text:
        errors.append("setup-pstack: must describe route discovery with list_subagent_models")

    _route, routes, _settings, route_errors = route_config(args.config)
    errors.extend(route_errors)
    for role in sorted(route_references - set(routes)):
        errors.append(f"{args.config}: missing model route referenced by a skill: {role}")
    for role in sorted(set(routes) - route_references):
        errors.append(f"{args.config}: unused model route: {role}")

    if errors:
        print("pstack audit failed")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"pstack audit passed: {len(names)} skills")
    return 0


if __name__ == "__main__":
    sys.exit(main())
