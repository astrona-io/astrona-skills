---
name: astrona-course-domain-build
description: Fill a scaffolded course with real material — create each module's playground, write the chapter prose and Mermaid diagrams, split modules that need depth, build capstone and module labs, generate section quizzes and the final domain quiz — driving the existing astrona-course-* skills one item at a time, resumable from `.astrona/build-state.yaml`. Phase 3 of three (`astrona-course-domain-plan` → `astrona-course-domain-scaffold` → build). Use after scaffolding, or to resume an unfinished course build.
---

# Course Domain Build (phase 3 of 3)

Walk the work list the blueprint implies and turn stubs into a finished course. This skill writes
almost nothing itself — it **drives the existing skills**, one item at a time, and records what
happened so a later session can resume.

```
plan      → .astrona/blueprint.yaml
scaffold  → tree + astrona.yaml + READMEs + course.md stubs
build     → playgrounds, prose, diagrams, labs, quizzes        (this skill)
```

## 1. Preconditions

1. `<course-root>` is the current directory unless the user names another.
2. `.astrona/blueprint.yaml` exists, and the tree is scaffolded. If `sections/` is missing or a
   module has no `course.md`, stop: *"Not scaffolded. Run `/astrona-course-domain-scaffold` first."*
3. Read [references/orchestration.md](references/orchestration.md) before the first item, and
   [references/diagrams.md](references/diagrams.md) before writing any chapter.

## 2. Build the work list

```
scripts/build_state.py <course-root> init [--only <section-id>]
scripts/build_state.py <course-root> status
```

`init` writes `.astrona/build-state.yaml` in dependency order and **preserves statuses already
recorded** — that is what makes a resume safe. `--reset` clears them; only use it when the user
asks to rebuild from scratch.

Show the user the list and the pending count. For a full course this is a long run: say roughly
how many items it is, and offer `--only <section-id>` to do one section now.

## 3. Work the list, one item at a time

```
scripts/build_state.py <course-root> next            # -> <key>\t<kind>\t<description>
… do the item …
scripts/build_state.py <course-root> mark <key> done|failed|skipped "<one-line note>"
```

Per `kind`, from [references/orchestration.md](references/orchestration.md):

| kind | What to run | Blueprint context to pass |
| --- | --- | --- |
| `playground` | `/astrona-course-lab create playground <section-id> <module-id>` | the module's `playground_env`, the course `environment` (runtime + pinned versions) |
| `course` | `/astrona-course-expand-material <section-id> <module-id>` with the playground policy already decided | objectives, outline beats, `diagrams`, `playground_env` |
| *(depth)* | `/astrona-course-deep-dive <section-id> <module-id>` when the finished chapter is past ~200 lines or has 3+ independently-jumpable subtopics | — |
| `lab` | `/astrona-course-lab create lab <section-id> <module-id>` then `/astrona-course-lab-docs <…>` | `lab_title`, `lab_objective`, the module's objectives |
| `capstone` | `/astrona-course-lab create lab` for `<section-id>/capstone` then `/astrona-course-lab-docs` | the section's `capstone.objective` and every module objective in the section |
| `quiz` | `/astrona-course-generate-assessment` against `sections/<section-id>/quiz.md` | every objective in the section |
| `quiz` (`course/final-quiz`) | `/astrona-course-generate-assessment` against `sections/final-domain-quiz.md` | every objective in the course |

Rules for the run:

- **One item at a time, in list order.** Never start a chapter before its playground exists — the
  chapter's "Try it" checkpoints are written against what the playground actually provides.
- **A failure does not stop the run.** `mark … failed "<why>"`, move to the next item, report it
  at the end. The exception is a repeated environment failure (the `astrona` CLI missing, no
  cluster): stop and ask, rather than marking ten items failed for the same reason.
- **Never mark an item `done` you did not verify.** A chapter is done when its Outline section is
  gone, its TODO markers are gone, and its validator passes. A playground is done when the
  directory and its `config.yaml` exist.
- Keep each module self-contained — no cross-references to sibling modules that the blueprint did
  not plan.
- The stub's `<!-- playground provides: … -->` comment and `## Outline` section are scaffolding.
  Delete both once the chapter is written.

## 4. Diagrams

Every `<!-- TODO(build): mermaid <type> — <shows> -->` marker is a planned diagram. Replace it
with a real Mermaid block following [references/diagrams.md](references/diagrams.md): quoted node
labels, under ~12 nodes, no colors, and one sentence after the block saying what to take from it.
Delete the marker. Add an unplanned diagram only when writing exposes a mechanism that genuinely
needs one.

```
scripts/check_diagrams.py <course-root> [--only <section-id>]
```

Run it after each section. Resolve every `FAIL` — an unquoted label renders as raw source in the
reader.

## 5. Close out

When the list is clear (or the `--only` section is):

1. Re-run the scaffold's manifest and tree sync so the new playgrounds, labs and deep-dive parts
   land in `astrona.yaml`, and the READMEs turn their placeholder paths into links:

   ```
   ~/.claude/skills/astrona-course-domain-scaffold/scripts/sync_manifest.py <course-root>
   ~/.claude/skills/astrona-course-domain-scaffold/scripts/scaffold_course.py <course-root>
   ~/.claude/skills/astrona-course-domain-scaffold/scripts/check_course_tree.sh <course-root>
   ```

2. `scripts/check_diagrams.py <course-root>`.
3. `scripts/build_state.py <course-root> status`.

## 6. Report

One row per item — key, status, and the note. Then:

- chapters written, with line counts, and which modules were split into deep-dive parts;
- playgrounds and labs created, and the `astrona` CLI version they were built for;
- diagrams written, by type;
- quizzes generated and how many questions each has;
- every `failed` item with its reason, and exactly what is left pending;
- validator results (tree check, diagram check);
- that nothing was committed, unless the user asked.

Never claim a lab ran, a cluster booted, or a command was executed unless it actually was.
