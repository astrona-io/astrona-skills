#!/usr/bin/env python3
"""Validate a curriculum blueprint written by /astrona-course-domain-plan.

    scripts/validate_blueprint.py <path-to-blueprint.yaml> [--quiet]

Exit 0 when the blueprint is usable (warnings allowed), 1 on any error,
2 on bad arguments or unreadable input.

Schema: references/blueprint-schema.md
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

SECTION_ID = re.compile(r"^section-\d{3}$")
MODULE_ID = re.compile(r"^module-\d{2}$")
COURSE_ID = re.compile(r"^ATS\d{3}$")
DIAGRAM_TYPES = {"flowchart", "sequence", "state", "er", "gantt", "timeline"}
RUNTIMES = {"kind", "qemu"}
WEAK_VERBS = ("understand", "learn", "know", "be familiar", "get comfortable",
              "appreciate", "explore", "gain insight")

errors: list[str] = []
warnings: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def text(value) -> str:
    return value.strip() if isinstance(value, str) else ""


def check_course(bp: dict) -> None:
    if bp.get("version") != 1:
        err("version: must be 1")
    if bp.get("mode", "new") not in {"new", "extend"}:
        err("mode: must be 'new' or 'extend'")

    course = bp.get("course")
    if not isinstance(course, dict):
        err("course: block missing")
        return
    if not COURSE_ID.match(str(course.get("id", ""))):
        err(f"course.id: {course.get('id')!r} does not match ATS<3 digits>")
    for key in ("title", "description"):
        if not text(course.get(key)):
            err(f"course.{key}: missing or empty")

    cert = course.get("certification")
    if cert is not None:
        if not isinstance(cert, dict):
            err("course.certification: must be a mapping (or omitted entirely)")
        else:
            for key in ("name", "code", "provider", "domain"):
                if not text(cert.get(key)):
                    err(f"course.certification.{key}: missing or empty")
            weight = cert.get("weight")
            if weight is not None and not (isinstance(weight, int) and 1 <= weight <= 100):
                err(f"course.certification.weight: {weight!r} is not an integer 1-100")

    env = course.get("environment")
    if not isinstance(env, dict):
        err("course.environment: block missing")
    else:
        runtime = env.get("runtime")
        if runtime not in RUNTIMES:
            err(f"course.environment.runtime: {runtime!r} not one of {sorted(RUNTIMES)}")
        for key, value in env.items():
            if key == "runtime":
                continue
            if not isinstance(value, str):
                err(f"course.environment.{key}: version values must be quoted strings")


def flag(bp: dict, holder: dict, name: str) -> bool:
    defaults = bp.get("defaults") or {}
    if name in holder:
        return bool(holder[name])
    return bool(defaults.get(name, False))


def check_module(bp: dict, sid: str, index: int, module: dict, titles: dict) -> None:
    where = f"{sid}.modules[{index}]"
    mid = str(module.get("id", ""))
    if not MODULE_ID.match(mid):
        err(f"{where}: id {mid!r} does not match module-<2 digits>")
    elif mid != f"module-{index + 1:02d}":
        err(f"{where}: id {mid} is out of sequence — expected module-{index + 1:02d}")

    title = text(module.get("title"))
    if not title:
        err(f"{where}: title missing")
    elif title.lower() in titles:
        err(f"{where}: title duplicates {titles[title.lower()]}")
    else:
        titles[title.lower()] = f"{sid}/{mid}"

    objectives = module.get("objectives") or []
    if not isinstance(objectives, list) or not 4 <= len(objectives) <= 7:
        err(f"{where}: needs 4-7 objectives, found {len(objectives) if isinstance(objectives, list) else 'none'}")
    for objective in objectives if isinstance(objectives, list) else []:
        low = text(objective).lower()
        if not low:
            err(f"{where}: empty objective")
        elif low.startswith(WEAK_VERBS):
            err(f"{where}: objective is not gradeable: {objective!r}")

    outline = module.get("outline") or []
    if not isinstance(outline, list) or len(outline) < 2:
        err(f"{where}: outline needs at least 2 teaching beats")
    elif len(outline) > 8:
        warn(f"{where}: {len(outline)} outline beats — this is probably two modules")

    diagrams = module.get("diagrams") or []
    if not isinstance(diagrams, list):
        err(f"{where}: diagrams must be a list")
    else:
        if len(diagrams) > 3:
            err(f"{where}: {len(diagrams)} diagrams — at most 3 per module")
        for d in diagrams:
            if not isinstance(d, dict):
                err(f"{where}: each diagram is a mapping with 'type' and 'shows'")
                continue
            if d.get("type") not in DIAGRAM_TYPES:
                err(f"{where}: diagram type {d.get('type')!r} not one of {sorted(DIAGRAM_TYPES)}")
            if not text(d.get("shows")):
                err(f"{where}: diagram {d.get('type')!r} has no 'shows' line")

    if flag(bp, module, "playground") and not text(module.get("playground_env")):
        err(f"{where}: playground is enabled but playground_env is empty")
    if flag(bp, module, "module_lab") or module.get("lab"):
        for key in ("lab_title", "lab_objective"):
            if not text(module.get(key)):
                err(f"{where}: lab is enabled but {key} is empty")


def check_sections(bp: dict) -> None:
    sections = bp.get("sections")
    if not isinstance(sections, list) or not sections:
        err("sections: missing or empty")
        return
    if len(sections) > 6:
        warn(f"sections: {len(sections)} sections — 3-6 is the working range")
    elif len(sections) < 3 and bp.get("mode", "new") == "new":
        warn(f"sections: only {len(sections)} — a full domain usually needs 3-6")

    existing = set((bp.get("existing") or {}).get("sections") or [])
    titles: dict[str, str] = {}
    previous = ""
    for i, section in enumerate(sections):
        if not isinstance(section, dict):
            err(f"sections[{i}]: must be a mapping")
            continue
        sid = str(section.get("id", ""))
        if not SECTION_ID.match(sid):
            err(f"sections[{i}]: id {sid!r} does not match section-<3 digits>")
        else:
            if sid in existing:
                err(f"{sid}: collides with an existing section listed under existing.sections")
            if previous and sid <= previous:
                err(f"{sid}: ids must ascend (previous was {previous})")
            previous = sid

        for key in ("title", "description", "curriculum_item"):
            if not text(section.get(key)):
                err(f"{sid}: {key} missing or empty")
        if text(section.get("curriculum_item")).lower() == "unverified":
            warn(f"{sid}: curriculum_item is 'unverified' — say so in the report")

        modules = section.get("modules")
        if not isinstance(modules, list) or not modules:
            err(f"{sid}: no modules")
        else:
            if len(modules) > 4:
                err(f"{sid}: {len(modules)} modules — 1-4 per section")
            for j, module in enumerate(modules):
                if isinstance(module, dict):
                    check_module(bp, sid, j, module, titles)
                else:
                    err(f"{sid}.modules[{j}]: must be a mapping")

        if flag(bp, section, "capstone"):
            capstone = section.get("capstone")
            if not isinstance(capstone, dict):
                err(f"{sid}: capstone is enabled but no capstone block is present")
            else:
                for key in ("title", "objective"):
                    if not text(capstone.get(key)):
                        err(f"{sid}.capstone.{key}: missing or empty")


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("-")]
    quiet = "--quiet" in argv[1:]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    path = Path(args[0])
    if not path.is_file():
        print(f"ERROR: no such file: {path}", file=sys.stderr)
        return 2
    try:
        blueprint = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        print(f"ERROR: {path} does not parse as YAML: {exc}", file=sys.stderr)
        return 2
    if not isinstance(blueprint, dict):
        print(f"ERROR: {path} is not a mapping", file=sys.stderr)
        return 2

    check_course(blueprint)
    check_sections(blueprint)

    for message in errors:
        print(f"error  {message}")
    for message in warnings:
        print(f"warn   {message}")
    if not quiet and not errors:
        sections = blueprint.get("sections") or []
        modules = sum(len(s.get("modules") or []) for s in sections if isinstance(s, dict))
        print(f"ok     {path}: {len(sections)} section(s), {modules} module(s), "
              f"{len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
