---
name: astrona-course-domain-scaffold
description: Turn an approved `.astrona/blueprint.yaml` into a real course repo — section and module directories, course.md stubs carrying the planned objectives, outline and diagram slots, section READMEs, the root README curriculum table, quiz stubs, and the astrona.yaml manifest — creating a new course or appending sections to an existing one without overwriting authored prose. Phase 2 of three (`astrona-course-domain-plan` → scaffold → `astrona-course-domain-build`). Do not use to write chapter prose, labs, or quizzes.
---

# Course Domain Scaffold (phase 2 of 3)

Materialise the blueprint. Directories, stubs, READMEs, manifest — **no teaching prose, no labs, no quiz questions**. Phase 3 fills those in.

```
plan                 → .astrona/blueprint.yaml
scaffold (this)      → tree + astrona.yaml + READMEs + course.md stubs
build                → playgrounds, prose, diagrams, labs, quizzes
```

Everything here is idempotent and safe to re-run: **an existing `course.md` or `quiz.md` is never overwritten**, and a README is only regenerated while it still carries its `<!-- astrona:generated … -->` marker.

## 1. Preconditions

1. `<course-root>` is the current directory unless the user names another.
2. `<course-root>/.astrona/blueprint.yaml` exists. If not, stop: *"No blueprint. Run `/astrona-course-domain-plan` first."* Never invent one here.
3. Re-validate it before touching anything:

   ```
   ~/.claude/skills/astrona-course-domain-plan/scripts/validate_blueprint.py <course-root>/.astrona/blueprint.yaml
   ```

   Any error → stop and report; the fix belongs in the plan phase.
4. Read [references/repo-layout.md](references/repo-layout.md) for the contract this phase produces.

In **extend mode** (`mode: extend`), the blueprint's `sections:` lists **only the new sections**; the ones already in `astrona.yaml` stay where they are and are picked up automatically for the root README table.

## 2. Dry run first

```
scripts/scaffold_course.py <course-root> --dry-run
```

Show the user the action list — `write` (new file), `skip` (already exists, left alone), `keep` (hand-maintained README, left alone), `dir` — and the counts. For an existing repo, confirm before proceeding; for a fresh one, just go.

## 3. Create the tree and stubs

```
scripts/scaffold_course.py <course-root>
```

Per module it writes `sections/<section-id>/<module-id>/course.md` containing, from the blueprint and nothing else:

- the module title as the single `#` H1;
- the `<!-- astrona:playground -->` callout with the real `astrona run` command, when the module has a playground;
- `## Learning objectives` — the planned objectives verbatim;
- `## Before you start` — a `<!-- TODO(build) -->` marker;
- `## Outline` — the planned beats, marked for phase 3 to turn into prose and then delete;
- `## Diagrams planned` — one `<!-- TODO(build): mermaid <type> — <shows> -->` per planned diagram;
- an HTML comment recording what the playground must provide.

It also writes the section `README.md`, the root `README.md`, `quiz.md` per section, `sections/final-domain-quiz.md`, and the empty `capstone/labs/` directory. Links to labs and capstones that do not exist yet are rendered as plain paths, not broken links; re-running scaffold after phase 3 upgrades them to links.

**Never hand-write these files instead of running the script.** If the output is wrong, the blueprint is wrong — fix it there and re-run.

## 4. Write or extend the manifest

```
scripts/sync_manifest.py <course-root>
```

- **No `astrona.yaml`** → writes a complete manifest: `training:` (id, title, description, certification, environment) then one `sections:` entry per blueprint section, each with `curriculum_item`, `readme`, `modules[].content[]`, `quiz:` and `capstone:`.
- **`astrona.yaml` present, `sections:` schema** → appends only the missing sections at the end of the list. Existing entries are never rewritten or reordered.
- **Flat `modules:` schema (older ATS repos)** → the script refuses and prints the rendered block. Translate it into that file's own shape by hand, or ask the user whether the repo should be migrated first.

Entries for playgrounds, labs and capstone labs are written **only once the directory exists on disk**, so every `path:` resolves. That is why this script is run again at the end of phase 3.

`--include-planned` emits them up front — use only when the user explicitly wants the manifest to describe work not yet done, and say that the tree check will report those paths as missing.

## 5. Validate

```
scripts/check_course_tree.sh <course-root>
```

Checks that the manifest parses, every `path:` exists, every module dir has a `course.md`, every course/quiz file is referenced, every relative link in a section README resolves, and code fences are balanced. Resolve every `FAIL` before reporting done. A `warn` about an unreferenced file is usually a missing `sync_manifest.py` re-run.

## 6. Report, then stop

State:

- sections and modules created, and how many files were skipped because they already existed;
- whether the manifest was created or appended to, and which sections were appended;
- whether the root README was regenerated or left alone (if left alone, give the user the table rows the script printed);
- the tree-check result.

End with the handoff:

> Tree, manifest and stubs are in place. Every `course.md` currently holds its objectives, outline and diagram slots and nothing else.
> Run `/astrona-course-domain-build` to create the playgrounds and write the material.

Do not write chapter prose, do not create playgrounds or labs, do not generate quiz questions in this phase. If the user asks for "just this one module" now, point them at `/astrona-course-expand-material` for that single file.
