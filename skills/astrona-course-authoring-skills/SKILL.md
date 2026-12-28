---
name: astrona-course-authoring-skills
description: Author and review Astrona technical course material — plan and generate a whole domain (sections + modules), expand chapters, split a module into deep-dive parts, build labs and playgrounds, write lab docs, design unguided challenges, review accuracy, and generate assessments. Use when writing, restructuring, or quality-checking course modules, lab docs, certification study material, or tutorials, and route to the matching sub-skill below.
---

# Course Authoring Skills

Umbrella router. Pick the sub-area for the task, invoke that skill, follow its workflow. Each
sub-skill is registered independently — invoke it directly (e.g. `/astrona-course-create-challenge`)
or let this router point you to it.

## Whole-course pipeline

A full domain — many sections, each with modules, playgrounds, labs and quizzes — is three
phases, each stoppable. Run them in order; each reads what the previous one wrote.

| Phase | Sub-skill | Produces |
| --- | --- | --- |
| 1. Design | `astrona-course-domain-plan` | `.astrona/blueprint.yaml` — sections, modules, objectives, playground needs, planned diagrams, capstones. Human approves it. |
| 2. Scaffold | `astrona-course-domain-scaffold` | Directory tree, `course.md` stubs, section + root READMEs, quiz stubs, `astrona.yaml` |
| 3. Build | `astrona-course-domain-build` | Playgrounds, chapter prose, Mermaid diagrams, labs, capstones, quizzes — resumable from `.astrona/build-state.yaml` |

Phase 3 drives the single-artifact skills below; it does not replace them.

## Single artifacts

| Task | Sub-skill | Validator (in that skill's folder) |
| --- | --- | --- |
| Expand or restructure one chapter / conceptual material | `astrona-course-expand-material` | `scripts/validate_chapter.py FILE` |
| Split one dense module into a landing page + ordered deep-dive parts | `astrona-course-deep-dive` | `scripts/check_split.sh ROOT SECTION MODULE` |
| Generate or maintain a lab or playground via the astrona CLI | `astrona-course-lab` | `scripts/validate_lab.py PATH` |
| Rewrite a lab's `question.md` / `solution.md` into exam-style docs | `astrona-course-lab-docs` | `scripts/check_lab_docs.sh PATH` |
| Design an unguided challenge (goal + constraints, no step list) | `astrona-course-create-challenge` | `scripts/validate_challenge.py FILE` |
| Review existing content for technical accuracy | `astrona-course-review-accuracy` | `scripts/extract_commands.py FILE` |
| Generate an assessment (quiz / knowledge check) | `astrona-course-generate-assessment` | `scripts/validate_assessment.py FILE` |

## Rules

- Invoke only the sub-skill that matches. Do not preload them all.
- One module, one chapter, one lab → use the single-artifact skill directly. Reach for the
  pipeline only when the unit of work is a whole section or a whole domain.
- `astrona-course-lab` is verb-dispatched: `/astrona-course-lab create lab ...`,
  `create playground <section-id> <module-id>`, `update <part> <target>`, `validate <target>`,
  `test <target>` — where `<target>` is `<section-id> <module-id>` (add `playground` for the
  playground).
- Each sub-skill folder carries its own `references/`, `assets/`, `scripts/`. Paths inside a
  sub-skill guide are relative to that sub-skill's own folder.
- Validator path is relative to the sub-skill folder, e.g.
  `~/.claude/skills/astrona-course-create-challenge/scripts/validate_challenge.py`.
- Diagrams are Mermaid, in the Markdown. House style lives in
  `astrona-course-domain-build/references/diagrams.md` — read it before writing one anywhere.
- Never claim a lab, challenge, or command was executed unless it was actually run in the stated
  environment.
