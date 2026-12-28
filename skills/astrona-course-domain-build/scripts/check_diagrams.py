#!/usr/bin/env python3
"""Check the Mermaid diagrams in a scaffolded/built course.

    scripts/check_diagrams.py <course-root> [--only <section-id>]
    scripts/check_diagrams.py <path-to-a-markdown-file>
    scripts/check_diagrams.py <any-directory-of-course-files>

With a course root that has .astrona/blueprint.yaml, checks per module:

  * every diagram planned in the blueprint has a mermaid block of that type in the
    module's course.md or one of its course-0N-*.md parts;
  * every mermaid block in those files declares a known diagram header;
  * node labels containing (, ), :, [, ], {, }, # or , are quoted;
  * `<!-- TODO(build): mermaid ... -->` slots left behind are reported;
  * warns on blocks with more than 12 nodes, or with no prose sentence after them.

Prints `ok` / `FAIL` / `warn` lines. Exit 0 when no FAIL, 1 otherwise, 2 on bad args.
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

HEADERS = {
    "flowchart": ("flowchart", "graph"),
    "sequence": ("sequencediagram",),
    "state": ("statediagram-v2", "statediagram"),
    "er": ("erdiagram",),
    "gantt": ("gantt",),
    "timeline": ("timeline",),
}
KNOWN = {h for group in HEADERS.values() for h in group} | {"classdiagram", "pie", "journey",
                                                            "mindmap", "quadrantchart"}
SPECIAL = re.compile(r"[():\[\]{}#,]")
# A node label: id["..."] / id[...] / id("...") etc.
LABEL = re.compile(r"[A-Za-z0-9_]+\s*([\[\(\{]{1,2})([^\]\)\}]*)[\]\)\}]{1,2}")

fails = 0
warns = 0


def fail(msg: str) -> None:
    global fails
    fails += 1
    print(f"FAIL  {msg}")


def warn(msg: str) -> None:
    global warns
    warns += 1
    print(f"warn  {msg}")


def blocks(text: str) -> list[tuple[int, str]]:
    """(start line number, body) for every ```mermaid fence."""
    out, lines, i = [], text.splitlines(), 0
    while i < len(lines):
        if lines[i].strip().startswith("```mermaid"):
            body, start = [], i + 1
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                body.append(lines[i])
                i += 1
            out.append((start, "\n".join(body)))
        i += 1
    return out


def header_of(body: str) -> str:
    for line in body.splitlines():
        line = line.strip()
        if line and not line.startswith("%%"):
            return line.split()[0].lower().rstrip(";")
    return ""


def kind_of(header: str) -> str:
    for kind, names in HEADERS.items():
        if header in names:
            return kind
    return ""


def check_file(path: Path, rel: str) -> list[str]:
    """Check every mermaid block in one file; return the diagram kinds it contains."""
    text = path.read_text(encoding="utf-8")
    kinds = []
    for todo in re.findall(r"<!--\s*TODO\(build\):\s*mermaid\s+`?([A-Za-z0-9_-]+)`?", text):
        warn(f"{rel}: unfilled diagram slot for a `{todo}` diagram")
    lines = text.splitlines()
    for start, body in blocks(text):
        header = header_of(body)
        if header not in KNOWN:
            fail(f"{rel}:{start}: mermaid block starts with {header!r}, not a known diagram type")
            continue
        kinds.append(kind_of(header) or header)
        # blank out correctly quoted labels first, so only unquoted ones are left to flag
        unquoted = re.sub(r'"[^"\n]*"', '""', body)
        unquoted = re.sub(r"'[^'\n]*'", "''", unquoted)
        for match in LABEL.finditer(unquoted):
            label = match.group(2).strip()
            if not label or label in {'""', "''"}:
                continue
            if SPECIAL.search(label):
                fail(f"{rel}:{start}: unquoted label with special characters: {label[:50]!r}")
        nodes = len(set(re.findall(r"^\s*([A-Za-z0-9_]+)\s*[\[\(\{]", body, re.M)))
        if nodes > 12:
            warn(f"{rel}:{start}: {nodes} nodes — consider splitting the diagram")
        after = "".join(lines[start + len(body.splitlines()) + 1:][:3]).strip()
        if not after or after.startswith(("#", "```", ">")):
            warn(f"{rel}:{start}: no explanation sentence directly after the diagram")
    return kinds


def report(checked: int) -> int:
    if fails == 0:
        print(f"ok    {checked} file(s) checked, {warns} warning(s)")
        return 0
    print(f"FAILED  {fails} problem(s), {warns} warning(s)")
    return 1


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    only = None
    if "--only" in argv:
        idx = argv.index("--only")
        if idx + 1 < len(argv):
            only = argv[idx + 1]
            args = [a for a in args if a != only]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    target = Path(args[0]).resolve()

    # A single Markdown file, or a course/module directory without a blueprint:
    # check the mermaid blocks that are there, skip the planned-vs-present report.
    if target.is_file():
        check_file(target, target.name)
        return report(1)
    blueprint_path = target / ".astrona" / "blueprint.yaml"
    if not blueprint_path.is_file():
        files = sorted(target.rglob("course*.md")) + sorted(target.rglob("quiz*.md"))
        if not files:
            print(f"ERROR: no blueprint at {blueprint_path} and no course*.md under {target}",
                  file=sys.stderr)
            return 2
        for path in files:
            check_file(path, path.relative_to(target).as_posix())
        return report(len(files))

    root = target
    blueprint = yaml.safe_load(blueprint_path.read_text(encoding="utf-8")) or {}

    checked = 0
    for section in blueprint.get("sections") or []:
        sid = str(section.get("id"))
        if only and sid != only:
            continue
        for module in section.get("modules") or []:
            mid = str(module.get("id"))
            mdir = root / "sections" / sid / mid
            if not mdir.is_dir():
                fail(f"{sid}/{mid}: module directory missing")
                continue
            found: list[str] = []
            for path in sorted(mdir.glob("course*.md")):
                checked += 1
                found += check_file(path, path.relative_to(root).as_posix())
            for planned in module.get("diagrams") or []:
                kind = str(planned.get("type", ""))
                if kind not in found:
                    warn(f"{sid}/{mid}: planned `{kind}` diagram not present yet "
                         f"({planned.get('shows', '')})")

    return report(checked)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
