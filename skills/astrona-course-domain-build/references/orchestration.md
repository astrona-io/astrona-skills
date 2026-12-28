# Driving the other skills

Phase 3 is an orchestrator. Every artifact is produced by a skill that already owns that job —
this file records what to hand each one, and how to tell whether it worked.

## Order, and why

For each section, in blueprint order:

```
module-01 playground → module-01 chapter → [deep-dive] → [module-01 lab]
module-02 playground → module-02 chapter → …
section quiz → section capstone
… then, once every section is done: the final domain quiz
```

- The **playground comes before the chapter** because the chapter's "Try it" checkpoints quote
  real commands against a real environment. Writing them first produces plausible-looking
  commands that were never run.
- The **quiz comes after every chapter in its section**, because it questions what was actually
  written, not what was planned.
- The **capstone comes last in a section**, because it combines every module in it.
- The **final quiz comes last overall**.

## playground

```
/astrona-course-lab create playground <section-id> <module-id>
```

Hand it: the blueprint's `playground_env` for that module verbatim, the course `environment`
(`runtime`, pinned tool versions), and the reminder that a playground is **ungraded** — no task,
no `astrona submit`, no validation block.

Done when `sections/<section-id>/<module-id>/playground/config.yaml` exists and
`~/.claude/skills/astrona-course-lab/scripts/validate_lab.py <that dir>` passes. Record the CLI
version in the state note.

The running machine is named `astro-<slug>` where `<slug>` is `metadata.name` in the playground's
`config.yaml` — the chapter's commands must use that name.

## course (the chapter)

```
/astrona-course-expand-material <section-id> <module-id>
```

The playground already exists, so the policy question that skill asks is already answered: it is
LINKED — say so in the invocation so it does not stop to ask.

Hand it, from the blueprint:

- the module's **objectives** — the chapter must cover every one, and nothing that is not in
  service of one;
- the **outline beats**, in order — they are the section headings, not a checklist to paste;
- what the **playground provides**, so checkpoints only use what is really there;
- the planned **diagrams** (`type` + `shows`), to be written per `references/diagrams.md`.

Then, in the file itself: delete the `## Outline` section, the
`<!-- playground provides: … -->` comment, and every `<!-- TODO(build) … -->` marker. A leftover
marker means the item is not done.

Done when `~/.claude/skills/astrona-course-expand-material/scripts/validate_chapter.py <file>
--module --with-playground` passes and no TODO marker remains.

**Depth.** If the finished chapter runs past ~200 lines, or has three or more subtopics a reader
would jump between, run `/astrona-course-deep-dive <section-id> <module-id>` to split it into a
landing page plus ordered parts. Note the split in the state note. Do not split a coherent
120-line chapter for symmetry.

## lab and capstone

```
/astrona-course-lab create lab <section-id> <module-id>          # module lab (opt-in)
/astrona-course-lab create lab <section-id> capstone             # section capstone
/astrona-course-lab-docs <target>                                # question.md + solution.md
```

Hand it the `lab_objective` (module) or `capstone.objective` (section), plus every objective the
lab is meant to grade, and the same environment constraints as the playground. A capstone grades
the whole section — if its checks only exercise the last module, it is wrong.

Run the lab docs skill **after** the lab's validation scripts exist; it derives the exam question
and the walkthrough from them.

Done when `validate_lab.py <lab dir>` passes and `question.md` / `solution.md` are not placeholders.

## quiz

```
/astrona-course-generate-assessment
```

Target `sections/<section-id>/quiz.md` (section) or `sections/final-domain-quiz.md` (course).
Hand it every objective in scope and the written chapters as the source — questions must be
answerable from what the course actually says, scenario-shaped, with explanations. Do not invent
coverage the material does not have; if an objective ended up untaught, say so instead of
questioning it.

The scaffold wrote a `## Coverage` list into the stub. It is the input, not part of the finished
quiz — replace it.

## Recording progress

After every item:

```
scripts/build_state.py <course-root> mark <key> done|failed|skipped "<one line>"
```

Notes that matter later: the CLI version a lab was built for, why an item failed, that a module
was split into N parts, how many questions a quiz has. `.astrona/build-state.yaml` is committed,
so the note is what a future session (or a colleague) reads first.

## When something fails

- **One item fails** (a scaffold error, a validator that will not pass): mark it `failed` with
  the reason, continue with the next item, and list it in the final report.
- **The same environment failure twice** (no `astrona` CLI, no Docker, no cluster): stop, report,
  ask. Marking twenty items failed for one missing binary helps nobody.
- **The blueprint turns out to be wrong** (a module that cannot be taught as planned, a
  playground that cannot provide what was promised): stop that item, say plainly what the
  blueprint got wrong, and ask whether to amend `.astrona/blueprint.yaml`. Do not silently
  redesign the curriculum mid-build — the blueprint is the approved record.
