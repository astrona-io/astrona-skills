# astrona-course-domain-build

**Phase 3 of 3.** Fills a scaffolded course with real material by driving the existing
`astrona-course-*` skills, one item at a time, with resumable state.

```
/astrona-course-domain-plan      →  .astrona/blueprint.yaml
/astrona-course-domain-scaffold  →  tree + astrona.yaml + READMEs + course.md stubs
/astrona-course-domain-build     →  playgrounds, prose, diagrams, labs, quizzes   ← you are here
```

## How to use it

```sh
cd ~/Developer/astrona.io/astrona-traning-series/ATS017

/astrona-course-domain-build                      # the whole course
/astrona-course-domain-build --only section-020   # one section now, the rest later
```

It builds the work list, shows you how many items it is, and works down the list. **A full course
is a long run** — one section at a time is the normal way to use it.

Interrupt it whenever you like. Re-invoking resumes: everything already marked `done` is skipped.

## What it does per item

| Item | Skill it calls | Done when |
| --- | --- | --- |
| `…/playground` | `/astrona-course-lab create playground` | `playground/config.yaml` exists and validates |
| `…/course` | `/astrona-course-expand-material`, then `/astrona-course-deep-dive` if the chapter outgrew one read | chapter validator passes, no `TODO(build)` markers, Outline section gone |
| `…/lab` | `/astrona-course-lab create lab` + `/astrona-course-lab-docs` | lab validates, `question.md` / `solution.md` are real |
| `<section>/quiz` | `/astrona-course-generate-assessment` | questions written against that section's objectives |
| `<section>/capstone` | `/astrona-course-lab create lab` + `/astrona-course-lab-docs` | lab validates and exercises the whole section |
| `course/final-quiz` | `/astrona-course-generate-assessment` | spans every section |

The order is fixed and it matters: **playground before chapter** (so the "Try it" commands are
written against a real environment, not a plausible one), chapter before quiz, capstone last in a
section, final quiz last overall.

## Progress and resuming

`.astrona/build-state.yaml` holds one row per item — `pending`, `done`, `failed` or `skipped`,
with a note. It is committed with the course, so a colleague or a session three days later picks up
exactly where this one stopped.

```sh
B=~/.claude/skills/astrona-course-domain-build/scripts
$B/build_state.py . status                 # the table: what is done, what is left
$B/build_state.py . init --only section-030  # add one section's items to the list
$B/build_state.py . next                   # the next pending item
$B/build_state.py . mark section-010/module-01/course done "3 parts, 6 checkpoints"
$B/build_state.py . init --reset           # start the list over (statuses cleared)
```

`init` never clears a status you already have — that is what makes a resume safe. Only `--reset`
does.

## Failures

- **One item fails** — it is marked `failed` with the reason, the run continues, and the final
  report lists it. Fix the cause and re-run; only the failed and pending items are attempted.
- **The same environment failure twice** (no `astrona` CLI, no Docker, no cluster) — the run stops
  and asks. Twenty items marked failed for one missing binary helps nobody.
- **The blueprint turns out to be wrong** — the run stops on that item and says what is wrong
  rather than silently redesigning the curriculum. Amend `.astrona/blueprint.yaml`, re-run
  `/astrona-course-domain-scaffold`, then continue.

## Diagrams

Mermaid is first-class in this material. The blueprint plans which diagrams each module needs, the
scaffold leaves a `<!-- TODO(build): mermaid <type> — <shows> -->` marker per diagram, and this
phase writes them: quoted node labels, under ~12 nodes, no colors, one sentence after each block
saying what to take from it.

```sh
$B/check_diagrams.py .                       # whole course, incl. planned-but-missing report
$B/check_diagrams.py . --only section-020
$B/check_diagrams.py sections/section-010/module-01/course.md   # one file, no blueprint needed
```

`references/diagrams.md` is the house style, per diagram type, with the mistakes that make a block
render as raw source — an unquoted label containing `(` or `:` is by far the most common.

## Closing out

When the list is clear, re-sync the manifest and READMEs so the new playgrounds, labs and
deep-dive parts are listed and the placeholder lab paths become links:

```sh
S=~/.claude/skills/astrona-course-domain-scaffold/scripts
$S/sync_manifest.py .
$S/scaffold_course.py .
$S/check_course_tree.sh .
$B/check_diagrams.py .
$B/build_state.py . status
```

## Files

| Path | What it is |
| --- | --- |
| `references/orchestration.md` | What to hand each sub-skill, in what order, and how to tell an item is genuinely done |
| `references/diagrams.md` | Mermaid house style per diagram type, with the render-breaking pitfalls |
| `scripts/build_state.py` | Work list and progress: `init` / `next` / `mark` / `status` |
| `scripts/check_diagrams.py` | Mermaid block checks; also runs on a single file or any directory without a blueprint |

## Troubleshooting

| Symptom | Cause / fix |
| --- | --- |
| `nothing pending` | The list is clear, or `--only` names a section with no items left |
| `ERROR: no such item: <key>` | Run `build_state.py . init` first — the blueprint changed since the list was built |
| `FAIL unquoted label with special characters` | `A[Policy (cluster-scoped)]` → `A["Policy (cluster-scoped)"]` |
| `warn planned <type> diagram not present yet` | The module's diagram slot has not been filled in |
| `warn unfilled diagram slot` | A `TODO(build)` marker is still in the file — the chapter is not done |
