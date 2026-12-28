---
name: astrona-course-domain-plan
description: Plan a complete course for one certification domain or technical subject — decompose it into sections, modules, learning objectives, playgrounds, diagrams, capstones and quizzes, and write an approved `.astrona/blueprint.yaml` the scaffold and build skills consume. Use when starting a new ATS course repo, adding a whole new domain/section set to an existing one, or reworking a course outline. Phase 1 of three (plan → `astrona-course-domain-scaffold` → `astrona-course-domain-build`). Do not use to write a single chapter, a lab, or a quiz.
---

# Course Domain Plan (phase 1 of 3)

Turn a domain — "Securing Workloads, 25% of the ICA exam", "everything a junior SRE needs about systemd" — into a **reviewed curriculum blueprint**. This phase writes exactly one file: `<course-root>/.astrona/blueprint.yaml`. No sections, no modules, no prose.

The blueprint is the contract for the next two phases:

```
plan  (this skill)   → .astrona/blueprint.yaml   ← human-approved design
scaffold             → tree + astrona.yaml + READMEs + course.md stubs
build                → playgrounds, prose, diagrams, labs, quizzes
```

**Stop after this phase.** The user approves the blueprint before anything is scaffolded.

## 1. Gather the inputs

Ask for whatever the invocation did not supply. Do not invent a certification, a weight, or a runtime.

| Input | Needed for | If missing |
| --- | --- | --- |
| Domain / subject | everything | ask — this is the one thing that cannot be defaulted |
| Course id (`ATS0NN`) | manifest, README, git URL | ask; for an existing repo read it from `astrona.yaml` |
| Course root | where the blueprint lands | default: current directory |
| Certification name / code / provider / domain / weight | `training.certification` | ask once; a non-certification course omits the whole block |
| Runtime (`kind` \| `qemu`) and pinned tool versions | playground and lab environments | ask; a course mixing both is legal but rare |
| Git URL | README run commands | derive `ssh://git@github.com/astrona-io/<ATSID>.git` unless told otherwise |
| Exam curriculum items | `curriculum_item` per section | ask for the official list; if the user has no list, say so in the blueprint rather than inventing item names |

**New repo or existing?** Check for `<course-root>/astrona.yaml`.

- **Missing** — new course. The blueprint describes the whole course.
- **Present** — existing course. Read it first: note the id, the schema (`sections:` v2 or flat `modules:` v1), the section ids already used, and the house titling. New sections continue the numbering (`section-050` after `section-040`); never renumber what exists. Record `mode: extend` and the existing ids in the blueprint so scaffold cannot collide with them.

## 2. Research before decomposing

A blueprint invented from memory produces modules that do not match the exam. Before drafting:

- Read the official curriculum / exam guide for the domain if the user supplied one or it is reachable.
- Read one existing ATS course in the same family for house style (module sizing, title voice, how a section maps to a curriculum item).
- List the concrete skills a candidate must *perform*, not the topics they must "know".

If you cannot verify the curriculum items, plan from the stated subject and say plainly in the report that the curriculum mapping is unverified.

## 3. Decompose

Read [references/blueprint-rules.md](references/blueprint-rules.md) before drafting. The short form:

- **3–6 sections.** A section is a competency cluster that a reader could be examined on as a unit, not a topic bucket.
- **1–4 modules per section.** A module is one thing the reader can *do* afterwards. If a module title needs "and", it is probably two modules — unless the two are useless apart.
- **Dependency order.** Section N may assume sections 1..N-1 and nothing else. Same inside a section. Teaching order beats exam taxonomy; `curriculum_item` carries the exam mapping so the ordering is free.
- **No overlap.** Each concept is taught in exactly one module; later modules reference it, never re-teach it.
- **Objectives are measurable.** 4–7 per module, each "After this you can …" with a verb you could grade (name, read, configure, choose, diagnose, prove). Never "understand" or "be familiar with".
- **Every module states what its playground must contain** — the environment, pre-installed components and deliberately-broken or deliberately-varied state a reader needs to observe the subject. This is what `astrona-course-domain-build` hands to `astrona-course-lab`.
- **Diagrams are planned, not improvised.** For each module list the diagrams that carry real mechanism — see section 4.
- **One capstone per section** that combines its modules into a single scenario.

## 4. Plan the diagrams

Course material in this series uses **Mermaid** heavily (`flowchart`, `sequenceDiagram`, `stateDiagram-v2`) and a reader is expected to be able to see a mechanism, not only read about it. Plan them here so build does not have to guess.

For each module record 0–3 entries under `diagrams:`, each with a `type` and a one-line `shows`:

| `type` | Use it for |
| --- | --- |
| `flowchart` | architecture, component relationships, decision/precedence trees |
| `sequence` | a request/packet/handshake crossing components in time |
| `state` | a lifecycle — the states an object moves through and what triggers each move |
| `er` | data/resource relationships where cardinality is the point |
| `gantt`/`timeline` | ordering of phases where duration matters (rare) |

Plan a diagram only when it shows something prose cannot: a flow, an ordering, a state change, a topology. A diagram that restates a bullet list is noise — leave it out. A module with no such structure legitimately has `diagrams: []`.

## 5. Write the blueprint

Fill [assets/blueprint-template.yaml](assets/blueprint-template.yaml) and write it to `<course-root>/.astrona/blueprint.yaml` (create `.astrona/` if needed). The schema is [references/blueprint-schema.md](references/blueprint-schema.md).

The blueprint is committed with the course — it is the design record, and both later phases read it. Never write it outside the course root, never into this skill's own folder.

Defaults, unless the user says otherwise:

```yaml
defaults:
  playground: true       # ungraded per-module sandbox
  module_lab: false      # graded per-module lab — opt in
  capstone: true         # graded per-section integration lab
  section_quiz: true     # quiz.md per section
  final_quiz: true       # sections/final-domain-quiz.md
```

Any module or section may override its own flag.

## 6. Validate

```
scripts/validate_blueprint.py <course-root>/.astrona/blueprint.yaml
```

It checks the schema, id shape and sequence (`section-010`, `section-020`, …; `module-01`, `module-02`, …), section/module counts against the bounds in section 3, objective counts and verbs, that every section has a curriculum item and a capstone when enabled, that every playground has a described environment, and that diagram entries use a known type. Resolve every error before showing the plan.

## 7. Present for approval, then stop

Show the user a compact table — one row per module:

```
section-010  Workload Identity And Mutual TLS        (Configuring Authentication)
  module-01  Inspect Workload Identity And Certificates   obj 5  playground  diagrams: flowchart, sequence
  module-02  Enforce mTLS With PeerAuthentication          obj 6  playground  diagrams: flowchart
  capstone   Workload Identity And Mutual TLS Capstone
```

Then state: total sections / modules / playgrounds / labs / quizzes, the runtime and versions, whether the curriculum mapping was verified, and the blueprint path.

End with the handoff and **do not continue**:

> Blueprint written to `.astrona/blueprint.yaml`. Review it — edit the file directly or tell me what to change.
> When it is right, run `/astrona-course-domain-scaffold` to create the tree, manifest and READMEs.

Do not scaffold, do not create directories, do not write a single `course.md` in this phase.
