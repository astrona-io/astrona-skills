# The course repo contract

What phase 2 produces, and what every later phase may assume.

## Tree

```
<course-root>/
├── astrona.yaml                      # manifest — the ordered curriculum
├── README.md                         # course landing page + section table
├── .astrona/
│   ├── blueprint.yaml                # design record (phase 1) — committed
│   └── build-state.yaml              # progress (phase 3) — committed
└── sections/
    ├── final-domain-quiz.md          # when defaults.final_quiz
    └── section-010/
        ├── README.md                 # section map — generated, regenerable
        ├── quiz.md                   # when the section quiz is enabled
        ├── capstone/
        │   └── labs/lab-01/          # created in phase 3 by astrona-course-lab
        ├── module-01/
        │   ├── course.md             # landing page / chapter
        │   ├── course-0N-*.md        # deep-dive parts, if the module needs them
        │   ├── playground/           # created in phase 3 (ungraded)
        │   └── labs/lab-01/          # only when the module opts into a graded lab
        └── module-02/
```

Ids are fixed by the blueprint: `section-0N0` (010, 020, …) and `module-0N` (01, 02, …).
Never renumber an existing one.

## Manifest (`astrona.yaml`, `sections:` schema)

```yaml
training:
  id: ATS0NN
  title: ...
  description: >
  certification: {name, code, provider, domain, weight}
  environment: {runtime: kind|qemu, <tool>: "<version>"}

sections:
  - id: section-010
    title: ...
    curriculum_item: ...          # the exam item this section maps to
    description: >
    readme: sections/section-010/README.md
    modules:
      - id: module-01
        title: ...
        content:
          - {type: reading,    title: "Module 1: ...",   path: .../course.md}
          - {type: reading,    title: "Module 1.1: ...", path: .../course-01-*.md}
          - {type: playground, title: "Module 1 playground", path: .../playground}
          - {type: lab,        title: "Module 1 lab: ...",   path: .../labs/lab-01}
    quiz:
      - {type: reading, title: "Section 010 Knowledge Check: ...", path: .../quiz.md}
    capstone:
      - {type: lab, title: "... Capstone", path: sections/section-010/capstone/labs/lab-01}

final:
  - {type: reading, title: "Final Certification Quiz: ...", path: sections/final-domain-quiz.md}
```

Notes:

- `quiz:` and `final:` are this pipeline's additions to the `sections:` schema — the older ATS
  repos carried quizzes as ordinary `reading` entries. Nothing in `astrona-cli` parses a
  course-level `astrona.yaml` (it reads a lab's `config.yaml` and a training path's `path.yaml`,
  neither with strict field checking), so the extra keys are inert today. If a future consumer
  rejects unknown keys, set `section_quiz` / `final_quiz` to false in the blueprint, or move
  those entries into a module's `content:` list as `reading` entries by hand.
- A path is written only once the target exists, so the manifest never points at nothing.
- The older flat `modules:` schema (one top-level entry per section, everything in one
  `content:` list) is still in the wild. `sync_manifest.py` will not edit it.

## Generated vs authored files

| File | Written by | Re-run behaviour |
| --- | --- | --- |
| `course.md`, `course-0N-*.md` | phase 2 stub, phase 3 prose | never overwritten once it exists |
| `quiz.md`, `final-domain-quiz.md` | phase 2 stub, phase 3 questions | never overwritten once it exists |
| `sections/*/README.md` | phase 2 | regenerated while the `<!-- astrona:generated section-readme -->` marker is present |
| root `README.md` | phase 2 | regenerated while the `<!-- astrona:generated root-readme -->` marker is present; otherwise the new table rows are printed for you to paste |
| `astrona.yaml` | phase 2 | append-only |
| `playground/`, `labs/` | phase 3 via `astrona-course-lab` | that skill's own rules |

Deleting a generated marker line is the supported way to take a README over by hand.

## Stub contract

A phase-2 `course.md` contains only what the blueprint already decided: title, playground
callout, objectives, a `## Before you start` TODO, the outline beats, and one
`<!-- TODO(build): mermaid <type> — <shows> -->` per planned diagram. Phase 3 replaces the
Outline section with real prose and deletes it. Anything else in the file was written by a
human or by phase 3 — leave it alone.
