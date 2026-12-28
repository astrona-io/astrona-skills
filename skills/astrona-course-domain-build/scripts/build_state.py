#!/usr/bin/env python3
"""Track phase-3 build progress in <course-root>/.astrona/build-state.yaml.

    scripts/build_state.py <course-root> init   [--only <section-id>] [--reset]
    scripts/build_state.py <course-root> next   [--only <section-id>]
    scripts/build_state.py <course-root> mark   <item-key> <done|failed|skipped> [note...]
    scripts/build_state.py <course-root> status [--only <section-id>]

Item keys are stable and derived from the blueprint:

    <section-id>/<module-id>/playground
    <section-id>/<module-id>/course
    <section-id>/<module-id>/lab
    <section-id>/quiz
    <section-id>/capstone
    course/final-quiz

`init` creates the work list in dependency order without touching statuses that
already exist (`--reset` clears them). `next` prints the first pending item as
`<key>\t<kind>\t<human description>` and exits 1 when nothing is left. `status`
prints the table to put in the final report.

Exit 0 on success, 1 when `next` has nothing pending, 2 on bad arguments.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str((Path(__file__).resolve().parents[2] /
                        "astrona-course-domain-scaffold" / "scripts")))

try:
    import yaml
except ImportError:  # pragma: no cover
    print("ERROR: PyYAML not installed — run `pip3 install pyyaml`", file=sys.stderr)
    sys.exit(2)

try:
    from blueprint_lib import flag, load, module_number  # type: ignore
except ImportError:  # the scaffold skill is not installed next to this one
    def load(root: Path) -> dict:
        path = root / ".astrona" / "blueprint.yaml"
        if not path.is_file():
            raise SystemExit(f"ERROR: no blueprint at {path}")
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}

    def flag(blueprint: dict, holder: dict, name: str, default: bool = False) -> bool:
        if isinstance(holder, dict) and name in holder:
            return bool(holder[name])
        return bool((blueprint.get("defaults") or {}).get(name, default))

    def module_number(module_id: str) -> int:
        digits = "".join(c for c in (module_id or "") if c.isdigit())
        return int(digits) if digits else 0

STATE_REL = Path(".astrona/build-state.yaml")
STATUSES = {"pending", "done", "failed", "skipped"}


def state_path(root: Path) -> Path:
    return root / STATE_REL


def work_items(blueprint: dict, only: str | None) -> list[dict]:
    """Every buildable item, in the order phase 3 must do them."""
    items: list[dict] = []
    for section in blueprint.get("sections") or []:
        sid = str(section.get("id"))
        if only and sid != only:
            continue
        for module in section.get("modules") or []:
            mid = str(module.get("id"))
            num = module_number(mid)
            title = str(module.get("title", "")).strip()
            if flag(blueprint, module, "playground"):
                items.append({"key": f"{sid}/{mid}/playground", "kind": "playground",
                              "what": f"playground for module {num}: {title}"})
            items.append({"key": f"{sid}/{mid}/course", "kind": "course",
                          "what": f"chapter for module {num}: {title}"})
            if flag(blueprint, module, "module_lab") or module.get("lab"):
                items.append({"key": f"{sid}/{mid}/lab", "kind": "lab",
                              "what": f"graded lab for module {num}: {title}"})
        if flag(blueprint, section, "section_quiz"):
            items.append({"key": f"{sid}/quiz", "kind": "quiz",
                          "what": f"knowledge check for {sid}: {section.get('title')}"})
        if flag(blueprint, section, "capstone") and section.get("capstone"):
            items.append({"key": f"{sid}/capstone", "kind": "capstone",
                          "what": f"capstone lab: {(section.get('capstone') or {}).get('title')}"})
    if not only and flag(blueprint, {}, "final_quiz"):
        items.append({"key": "course/final-quiz", "kind": "quiz",
                      "what": "final domain quiz across every section"})
    return items


def read_state(root: Path) -> dict:
    path = state_path(root)
    if not path.is_file():
        return {"version": 1, "items": []}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    data.setdefault("items", [])
    return data


def write_state(root: Path, state: dict) -> None:
    path = state_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# Phase-3 build progress — written by /astrona-course-domain-build.\n"
        "# Commit it: a later session resumes from here.\n\n"
        + yaml.safe_dump(state, sort_keys=False, width=100, allow_unicode=True),
        encoding="utf-8")


def cmd_init(root: Path, only: str | None, reset: bool) -> int:
    blueprint = load(root)
    state = read_state(root)
    previous = {} if reset else {i["key"]: i for i in state["items"] if isinstance(i, dict)}
    items = []
    for item in work_items(blueprint, only):
        old = previous.get(item["key"], {})
        items.append({**item,
                      "status": old.get("status", "pending"),
                      "note": old.get("note", "")})
    if only:
        # keep items from other sections untouched
        keep = [i for i in state["items"]
                if isinstance(i, dict) and not str(i.get("key", "")).startswith(f"{only}/")]
        keys = {i["key"] for i in items}
        items = [i for i in keep if i.get("key") not in keys] + items
    state["items"] = items
    write_state(root, state)
    pending = sum(1 for i in items if i["status"] == "pending")
    print(f"{len(items)} item(s), {pending} pending -> {state_path(root)}")
    return 0


def cmd_next(root: Path, only: str | None) -> int:
    state = read_state(root)
    for item in state["items"]:
        if not isinstance(item, dict) or item.get("status") != "pending":
            continue
        if only and not str(item.get("key", "")).startswith(f"{only}/"):
            continue
        print(f"{item['key']}\t{item.get('kind', '')}\t{item.get('what', '')}")
        return 0
    print("nothing pending")
    return 1


def cmd_mark(root: Path, key: str, status: str, note: str) -> int:
    if status not in STATUSES:
        print(f"ERROR: status must be one of {sorted(STATUSES)}", file=sys.stderr)
        return 2
    state = read_state(root)
    for item in state["items"]:
        if isinstance(item, dict) and item.get("key") == key:
            item["status"] = status
            if note:
                item["note"] = note
            write_state(root, state)
            print(f"{key} -> {status}")
            return 0
    print(f"ERROR: no such item: {key} (run `init` first)", file=sys.stderr)
    return 2


def cmd_status(root: Path, only: str | None) -> int:
    state = read_state(root)
    counts: dict[str, int] = {}
    rows = []
    for item in state["items"]:
        if not isinstance(item, dict):
            continue
        if only and not str(item.get("key", "")).startswith(f"{only}/"):
            continue
        status = item.get("status", "pending")
        counts[status] = counts.get(status, 0) + 1
        note = f"  {item['note']}" if item.get("note") else ""
        rows.append(f"{status:8} {item.get('key', ''):44} {item.get('kind', ''):11}{note}")
    print("\n".join(rows) if rows else "(no items — run `init`)")
    print("\n" + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))
    return 0


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    only = None
    if "--only" in argv:
        idx = argv.index("--only")
        if idx + 1 < len(argv):
            only = argv[idx + 1]
            args = [a for a in args if a != only]
    reset = "--reset" in argv
    if len(args) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    root = Path(args[0]).resolve()
    if not root.is_dir():
        print(f"ERROR: not a directory: {root}", file=sys.stderr)
        return 2
    command = args[1]
    if command == "init":
        return cmd_init(root, only, reset)
    if command == "next":
        return cmd_next(root, only)
    if command == "status":
        return cmd_status(root, only)
    if command == "mark":
        if len(args) < 4:
            print(__doc__, file=sys.stderr)
            return 2
        return cmd_mark(root, args[2], args[3], " ".join(args[4:]))
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
