#!/usr/bin/env python3
"""Shared blueprint loading + naming helpers for the scaffold and build phases.

Importable (`from blueprint_lib import load, Course`) and runnable for a quick dump:

    scripts/blueprint_lib.py <course-root>          # summary of the blueprint
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print("ERROR: PyYAML not installed — run `pip3 install pyyaml`", file=sys.stderr)
    sys.exit(2)

BLUEPRINT_REL = Path(".astrona/blueprint.yaml")


def blueprint_path(root: Path) -> Path:
    return root / BLUEPRINT_REL


def load(root: Path) -> dict:
    """Load <root>/.astrona/blueprint.yaml. Raises SystemExit(2) with a clear message."""
    path = blueprint_path(root)
    if not path.is_file():
        raise SystemExit(f"ERROR: no blueprint at {path} — run /astrona-course-domain-plan first")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise SystemExit(f"ERROR: {path} does not parse as YAML: {exc}")
    if not isinstance(data, dict) or "sections" not in data:
        raise SystemExit(f"ERROR: {path} is not a blueprint (no 'sections' key)")
    return data


def flag(blueprint: dict, holder: dict, name: str, default: bool = False) -> bool:
    """Effective boolean for a flag, honouring a per-section/per-module override."""
    if isinstance(holder, dict) and name in holder:
        return bool(holder[name])
    return bool((blueprint.get("defaults") or {}).get(name, default))


def module_number(module_id: str) -> int:
    match = re.search(r"(\d+)$", module_id or "")
    return int(match.group(1)) if match else 0


def section_number(section_id: str) -> str:
    match = re.search(r"(\d+)$", section_id or "")
    return match.group(1) if match else section_id


def slug(value: str, words: int = 6) -> str:
    """kebab-case slug, trimmed to `words` words — used for file names."""
    cleaned = re.sub(r"[^a-z0-9]+", "-", (value or "").lower()).strip("-")
    parts = [p for p in cleaned.split("-") if p]
    if words > 0:
        parts = parts[:words]
    return "-".join(parts)[:80]


def module_dir(root: Path, section_id: str, module_id: str) -> Path:
    return root / "sections" / section_id / module_id


def section_dir(root: Path, section_id: str) -> Path:
    return root / "sections" / section_id


def rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def git_url(blueprint: dict) -> str:
    course = blueprint.get("course") or {}
    url = (course.get("git_url") or "").strip()
    if url:
        return url
    return f"ssh://git@github.com/astrona-io/{course.get('id', 'ATS000')}.git"


def iter_modules(blueprint: dict):
    """Yield (section, module) pairs in blueprint order."""
    for section in blueprint.get("sections") or []:
        for module in section.get("modules") or []:
            yield section, module


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    root = Path(argv[1]).resolve()
    blueprint = load(root)
    course = blueprint.get("course") or {}
    print(f"{course.get('id')}  {course.get('title')}  mode={blueprint.get('mode', 'new')}")
    for section in blueprint.get("sections") or []:
        modules = section.get("modules") or []
        print(f"  {section.get('id')}  {section.get('title')}  ({len(modules)} module(s))")
        for module in modules:
            marks = []
            if flag(blueprint, module, "playground"):
                marks.append("playground")
            if flag(blueprint, module, "module_lab") or module.get("lab"):
                marks.append("lab")
            diagrams = ", ".join(d.get("type", "?") for d in (module.get("diagrams") or []))
            if diagrams:
                marks.append(f"diagrams: {diagrams}")
            print(f"    {module.get('id')}  {module.get('title')}  {'  '.join(marks)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
