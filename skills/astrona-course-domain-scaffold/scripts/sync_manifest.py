#!/usr/bin/env python3
"""Create or extend a course's astrona.yaml from the approved blueprint.

    scripts/sync_manifest.py <course-root> [--dry-run] [--include-planned]

Behaviour:

  * No astrona.yaml       -> writes a complete v2 manifest (training + sections).
  * astrona.yaml present  -> APPENDS only the blueprint sections that are missing,
                             at the end of the existing top-level `sections:` list.
                             Existing entries are never rewritten, reordered or removed.
  * Flat `modules:` v1 manifest (ATS007 style) -> refuses to edit, prints the rendered
                             v2 block and says what to do. Nothing is written.

Entries for a playground / lab / capstone lab are emitted only when that directory
actually exists on disk, so every `path:` in the manifest resolves. Re-run after
/astrona-course-domain-build creates them, or pass --include-planned to emit them
up front (check_course_tree.sh will then report the missing paths).

Exit 0 on success, 1 when a v1 manifest blocks the append, 2 on bad arguments.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from blueprint_lib import (  # noqa: E402
    flag, load, module_number, section_number,
)

try:
    import yaml
except ImportError:  # pragma: no cover
    print("ERROR: PyYAML not installed — run `pip3 install pyyaml`", file=sys.stderr)
    sys.exit(2)

IND = "  "


def block_scalar(text: str, indent: int) -> str:
    """Render a folded block scalar body at `indent` spaces."""
    pad = " " * indent
    words = " ".join(str(text or "").split())
    lines, current = [], ""
    for word in words.split(" "):
        if len(current) + len(word) + 1 > 72:
            lines.append(current)
            current = word
        else:
            current = f"{current} {word}".strip()
    if current:
        lines.append(current)
    return "\n".join(f"{pad}{line}" for line in lines)


def quote(text: str) -> str:
    return '"' + str(text).replace('"', "'").strip() + '"'


def entry(kind: str, title: str, path: str, indent: int) -> list[str]:
    pad = " " * indent
    return [f"{pad}- type: {kind}", f"{pad}  title: {quote(title)}", f"{pad}  path: {path}"]


def module_entries(root: Path, blueprint: dict, section: dict, module: dict,
                   include_planned: bool) -> list[str]:
    sid, mid = section["id"], module["id"]
    num = module_number(mid)
    title = str(module.get("title", "")).strip()
    base = f"sections/{sid}/{mid}"
    out = [f"{IND * 3}- id: {mid}", f"{IND * 4}title: {title}", f"{IND * 4}content:"]
    out += entry("reading", f"Module {num}: {title}", f"{base}/course.md", len(IND) * 5)

    # deep-dive parts, if /astrona-course-deep-dive has already produced them
    mdir = root / "sections" / sid / mid
    for part in sorted(mdir.glob("course-[0-9][0-9]-*.md")) if mdir.is_dir() else []:
        idx = part.name.split("-")[1]
        heading = first_heading(part) or part.stem
        out += entry("reading", f"Module {num}.{int(idx)}: {heading}",
                     f"{base}/{part.name}", len(IND) * 5)

    if flag(blueprint, module, "playground"):
        if include_planned or (mdir / "playground").is_dir():
            out += entry("playground", f"Module {num} playground",
                         f"{base}/playground", len(IND) * 5)
    if flag(blueprint, module, "module_lab") or module.get("lab"):
        lab = mdir / "labs" / "lab-01"
        if include_planned or lab.is_dir():
            lab_title = str(module.get("lab_title") or f"Module {num} lab").strip()
            out += entry("reading", "Question", f"{base}/labs/lab-01/question.md", len(IND) * 5)
            out += entry("reading", "Solution Walkthrough",
                         f"{base}/labs/lab-01/solution.md", len(IND) * 5)
            out += entry("lab", f"Module {num} lab: {lab_title}",
                         f"{base}/labs/lab-01", len(IND) * 5)
    return out


def first_heading(path: Path) -> str:
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                head = line[2:].strip()
                return head.split("—", 1)[-1].strip() if head.startswith("Part ") else head
    except OSError:
        pass
    return ""


def section_block(root: Path, blueprint: dict, section: dict, include_planned: bool) -> list[str]:
    sid = section["id"]
    out = [
        f"{IND}- id: {sid}",
        f"{IND * 2}title: {str(section.get('title', '')).strip()}",
        f"{IND * 2}curriculum_item: {quote(section.get('curriculum_item', ''))}",
        f"{IND * 2}description: >",
        block_scalar(section.get("description", ""), len(IND) * 3),
        f"{IND * 2}readme: sections/{sid}/README.md",
        f"{IND * 2}modules:",
    ]
    for module in section.get("modules") or []:
        out += module_entries(root, blueprint, section, module, include_planned)

    if flag(blueprint, section, "section_quiz"):
        if include_planned or (root / "sections" / sid / "quiz.md").is_file():
            out.append(f"{IND * 2}quiz:")
            out += entry("reading",
                         f"Section {section_number(sid)} Knowledge Check: {section.get('title')}",
                         f"sections/{sid}/quiz.md", len(IND) * 3)
    if flag(blueprint, section, "capstone") and section.get("capstone"):
        capstone_dir = root / "sections" / sid / "capstone" / "labs" / "lab-01"
        if include_planned or capstone_dir.is_dir():
            out.append(f"{IND * 2}capstone:")
            out += entry("lab", section["capstone"].get("title", f"{section.get('title')} Capstone"),
                         f"sections/{sid}/capstone/labs/lab-01", len(IND) * 3)
    return out


def final_block(root: Path, blueprint: dict, include_planned: bool) -> list[str]:
    """Top-level `final:` block for the whole-domain quiz, when it exists."""
    if not flag(blueprint, {}, "final_quiz"):
        return []
    path = root / "sections" / "final-domain-quiz.md"
    if not include_planned and not path.is_file():
        return []
    course = blueprint.get("course") or {}
    cert = course.get("certification") or {}
    domain = cert.get("domain") or course.get("title") or "Domain"
    return ["", "final:"] + entry("reading", f"Final Certification Quiz: {domain}",
                                  "sections/final-domain-quiz.md", len(IND))


def header(blueprint: dict) -> list[str]:
    course = blueprint.get("course") or {}
    cert = course.get("certification") or {}
    env = course.get("environment") or {}
    out = [
        f"# Course manifest for {course.get('id')} — {course.get('title')}.",
        "#",
        "# Each module is a reading landing page (course.md) plus, where the subject needs",
        "# it, ordered deep-dive parts (course-0N-*.md), an ungraded playground, and the",
        "# section's capstone lab.",
        "#",
        "# Every `path:` is relative to this file.",
        "",
        "training:",
        f"{IND}id: {course.get('id')}",
        f"{IND}title: {course.get('title')}",
        f"{IND}description: >",
        block_scalar(course.get("description", ""), len(IND) * 2),
    ]
    if cert:
        out += [
            "",
            f"{IND}certification:",
            f"{IND * 2}name: {cert.get('name')}",
            f"{IND * 2}code: {cert.get('code')}",
            f"{IND * 2}provider: {cert.get('provider')}",
            f"{IND * 2}domain: {cert.get('domain')}",
        ]
        if cert.get("weight") is not None:
            out.append(f"{IND * 2}weight: {cert['weight']}")
    if env:
        out += ["", f"{IND}environment:"]
        for key, value in env.items():
            rendered = value if key == "runtime" else f'"{value}"'
            out.append(f"{IND * 2}{key}: {rendered}")
    out += ["", "sections:"]
    return out


def existing_section_ids(manifest: dict) -> tuple[str, list[str]]:
    if isinstance(manifest.get("sections"), list):
        return "v2", [str(s.get("id")) for s in manifest["sections"] if isinstance(s, dict)]
    if isinstance(manifest.get("modules"), list):
        return "v1", [str(m.get("id")) for m in manifest["modules"] if isinstance(m, dict)]
    return "unknown", []


def insertion_point(lines: list[str]) -> int:
    """Index just past the end of the top-level `sections:` list."""
    start = next((i for i, l in enumerate(lines) if l.rstrip() == "sections:"), None)
    if start is None:
        return len(lines)
    for i in range(start + 1, len(lines)):
        line = lines[i]
        if line.strip() and not line.startswith((" ", "\t", "#")):
            return i
    return len(lines)


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("-")]
    flags = {a for a in argv[1:] if a.startswith("-")}
    unknown = flags - {"--dry-run", "--include-planned"}
    if len(args) != 1 or unknown:
        print(__doc__, file=sys.stderr)
        return 2
    dry = "--dry-run" in flags
    include_planned = "--include-planned" in flags
    root = Path(args[0]).resolve()
    if not root.is_dir():
        print(f"ERROR: not a directory: {root}", file=sys.stderr)
        return 2

    blueprint = load(root)
    manifest_path = root / "astrona.yaml"
    sections = blueprint.get("sections") or []

    if not manifest_path.exists():
        body = header(blueprint)
        for section in sections:
            body += section_block(root, blueprint, section, include_planned)
        body += final_block(root, blueprint, include_planned)
        text = "\n".join(body) + "\n"
        if not dry:
            manifest_path.write_text(text, encoding="utf-8")
        print(f"{'(dry run) ' if dry else ''}created astrona.yaml with "
              f"{len(sections)} section(s)")
        return 0

    try:
        manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as exc:
        print(f"ERROR: existing astrona.yaml does not parse: {exc}", file=sys.stderr)
        return 2
    schema, present = existing_section_ids(manifest)

    missing = [s for s in sections if str(s.get("id")) not in present]
    if not missing:
        print(f"astrona.yaml already lists every blueprint section ({schema}) — nothing to append")
        print("re-run after /astrona-course-domain-build to pick up new playgrounds and labs, "
              "or edit entries by hand")
        return 0

    rendered: list[str] = []
    for section in missing:
        rendered += section_block(root, blueprint, section, include_planned) + [""]

    if schema != "v2":
        print(f"ERROR: existing astrona.yaml uses the flat `modules:` schema ({schema}); "
              "this script only appends to the `sections:` schema.", file=sys.stderr)
        print("Add the following by hand, translated to that file's own shape:\n", file=sys.stderr)
        print("\n".join(rendered), file=sys.stderr)
        return 1

    lines = manifest_path.read_text(encoding="utf-8").splitlines()
    at = insertion_point(lines)
    updated = lines[:at] + rendered + lines[at:]
    text = "\n".join(updated).rstrip("\n") + "\n"
    if not dry:
        manifest_path.write_text(text, encoding="utf-8")
    print(f"{'(dry run) ' if dry else ''}appended {len(missing)} section(s) to astrona.yaml: "
          + ", ".join(str(s.get('id')) for s in missing))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
