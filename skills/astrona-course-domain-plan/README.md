# astrona-course-domain-plan

**Phase 1 of 3.** Turns a domain into a reviewed curriculum blueprint. Writes exactly one file —
`<course-root>/.astrona/blueprint.yaml` — and stops for your approval.

```
/astrona-course-domain-plan      →  .astrona/blueprint.yaml        ← you approve this
/astrona-course-domain-scaffold  →  tree + astrona.yaml + READMEs + course.md stubs
/astrona-course-domain-build     →  playgrounds, prose, diagrams, labs, quizzes
```

## How to use it

Run it **from inside the course repo** (or say where the repo is). For a brand-new course, an
empty directory is enough.

```sh
cd ~/Developer/astrona.io/astrona-traning-series/ATS017

# new course
/astrona-course-domain-plan Securing Workloads, 25% of the Istio Certified Associate exam,
  kind runtime, Istio 1.30.5

# add sections to a course that already exists
/astrona-course-domain-plan add a section on ambient-mode authorization to this course
```

### What it will ask you

Anything it cannot safely default. Save a round trip by putting it in the invocation:

| It needs | Example |
| --- | --- |
| The domain or subject | `Securing Workloads` |
| Course id | `ATS017` (read from `astrona.yaml` when the repo already exists) |
| Certification name / code / provider / domain / weight | `Istio Certified Associate / ICA / CNCF / Securing Workloads / 25` |
| Runtime and pinned versions | `kind`, `istio 1.30.5` |
| The official curriculum items | the exam guide's own list of topics |

No certification? Say so — the whole `certification` block is dropped. No curriculum item list?
It plans from the subject and marks the mapping `unverified` in the report rather than inventing
exam taxonomy.

### What you get back

A table, one row per module, then the blueprint path:

```
section-010  Workload Identity And Mutual TLS        (Configuring Authentication)
  module-01  Inspect Workload Identity And Certificates   obj 5  playground  diagrams: flowchart, sequence
  module-02  Enforce mTLS With PeerAuthentication          obj 6  playground  diagrams: flowchart
  capstone   Workload Identity And Mutual TLS Capstone
```

### Reviewing the blueprint

This is the point of the phase. Read `.astrona/blueprint.yaml` and change what is wrong —
**editing the file by hand is expected and supported**; the later phases read the file, not the
conversation. Things worth checking:

- Does each module title name something the reader can *do*?
- Is every objective gradeable? "Understand X" is rejected by the validator; "Name / read /
  convert / diagnose X" is what you want.
- Does each `playground_env` describe the *deliberate variation* to observe — the second service
  account, the unencrypted caller, the unpartitioned disk — and what is deliberately absent?
- Are the diagrams the right ones? `type` + `shows` per diagram; 0–3 per module.
- Is the order a dependency order, so section N only needs 1..N-1?

Re-run the skill to amend it, or edit and re-validate yourself:

```sh
~/.claude/skills/astrona-course-domain-plan/scripts/validate_blueprint.py .astrona/blueprint.yaml
```

Then move on:

```sh
/astrona-course-domain-scaffold
```

## Defaults

```yaml
defaults:
  playground: true       # ungraded per-module sandbox
  module_lab: false      # graded per-module lab — opt in per module with `lab: true`
  capstone: true         # graded per-section integration lab
  section_quiz: true     # quiz.md per section
  final_quiz: true       # sections/final-domain-quiz.md
```

Any section or module can override its own flag.

## Scripts

| Script | What it does |
| --- | --- |
| `scripts/validate_blueprint.py <blueprint.yaml> [--quiet]` | Schema, id shape and sequence, section/module counts, 4–7 gradeable objectives, diagram types, playgrounds without an environment description, duplicate module titles. Exit 0 ok, 1 errors, 2 bad input. |

## References

| File | Read it when |
| --- | --- |
| `references/blueprint-rules.md` | Deciding how to cut the domain — section vs module, sizing, ordering, objective quality, capstones, extending an existing course |
| `references/blueprint-schema.md` | Hand-editing the blueprint, or writing tooling against it |
| `assets/blueprint-template.yaml` | Starting one manually |

## Troubleshooting

| Symptom | Cause / fix |
| --- | --- |
| `error  <id>: collides with an existing section` | In extend mode, `sections:` lists only the **new** sections; the old ones belong under `existing.sections` |
| `error  objective is not gradeable` | Rewrite it with a verb you could grade — name, read, configure, choose, diagnose, prove |
| `error  playground is enabled but playground_env is empty` | Describe the environment, or set `playground: false` for that module |
| `ERROR: PyYAML not installed` | `pip3 install pyyaml` |
