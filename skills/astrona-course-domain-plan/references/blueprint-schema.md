# Blueprint schema (`.astrona/blueprint.yaml`)

One file, committed with the course. Written by `astrona-course-domain-plan`, read by
`astrona-course-domain-scaffold` and `astrona-course-domain-build`. Validated by
`scripts/validate_blueprint.py`.

```yaml
version: 1

mode: new                    # new | extend  (extend = astrona.yaml already exists)

course:
  id: ATS017                 # ATS + 3 digits
  title: Securing Workloads
  git_url: ssh://git@github.com/astrona-io/ATS017.git
  description: >
    One paragraph. Becomes training.description in astrona.yaml and the
    opening of the root README.
  certification:             # omit the whole block for a non-certification course
    name: Istio Certified Associate
    code: ICA
    provider: CNCF
    domain: Securing Workloads
    weight: 25               # percent of the exam, integer
  environment:
    runtime: kind            # kind | qemu — what the labs boot
    # any number of pinned tool versions, free-form keys, string values:
    istio: "1.30.5"

defaults:                    # per-section / per-module flags may override each of these
  playground: true
  module_lab: false
  capstone: true
  section_quiz: true
  final_quiz: true

existing:                    # only when mode: extend — what is already in the repo,
  schema: v2                 # so scaffold appends instead of colliding. v1 = flat
  sections:                  # `modules:` manifest (ATS007 style), v2 = `sections:`
    - section-010            # (ATS015 style).
    - section-020

sections:
  - id: section-030          # section-0N0, ascending, gaps allowed but discouraged
    title: End-User Authentication With JWT
    curriculum_item: Configuring Authentication (mTLS, JWT)
    description: >
      One paragraph: what this section makes the reader able to do, and why it
      sits here in the order.
    quiz: true               # optional override of defaults.section_quiz
    modules:
      - id: module-01        # module-0N, ascending within the section
        title: Validate A JWT At The Sidecar
        objectives:          # 4–7, each "After this you can …", gradeable verb
          - Name the three RequestAuthentication fields that decide which tokens are accepted
          - Read a rejected request's response code and say which stage refused it
        outline:             # the teaching beats, in order — becomes the course.md stub
          - What a JWT carries and which parts a mesh actually checks
          - RequestAuthentication vs AuthorizationPolicy — authentication is not authorization
        diagrams:            # 0–3; plan only what shows mechanism
          - type: sequence   # flowchart | sequence | state | er | gantt | timeline
            shows: Request path through JWT validation to authorization decision
        playground: true     # optional override of defaults.playground
        playground_env: >    # required when playground is true — what build hands
          kind cluster with Istio installed, namespace `edge` with an httpbin
          workload and a local JWKS issuer serving both a valid and an expired token.
        lab: false           # optional override of defaults.module_lab
        lab_title: ...       # required when lab is true
        lab_objective: >     # required when lab is true — what the reader must achieve
          ...
        notes: >             # optional, free-form, carried to build as context
          ...
    capstone:                # omit when capstone is false for this section
      title: End-User Authentication Capstone
      objective: >
        One paragraph scenario combining this section's modules.
```

## Rules the validator enforces

- `version: 1`, `mode` in `{new, extend}`.
- `course.id` matches `^ATS[0-9]{3}$`; `course.title` and `course.description` non-empty.
- `certification.weight`, when present, is an integer 1–100.
- `environment.runtime` in `{kind, qemu}`; every other environment value is a string.
- 3–6 sections (warn outside, error below 1); ids match `^section-[0-9]{3}$`, strictly ascending, and disjoint from `existing.sections`.
- 1–4 modules per section; ids match `^module-[0-9]{2}$`, ascending, contiguous from `module-01`.
- Every section has a non-empty `title`, `description`, and `curriculum_item` (the literal string `unverified` is allowed and is surfaced in the report).
- 4–7 objectives per module; none may start with `understand`, `learn`, `know`, `be familiar`, `get comfortable`, `appreciate`.
- 2+ outline entries per module.
- `diagrams[].type` in the known set; `diagrams[].shows` non-empty; at most 3 per module.
- `playground: true` requires a non-empty `playground_env`; `lab: true` requires `lab_title` and `lab_objective`.
- `capstone` present with a `title` and `objective` whenever the effective capstone flag is true.
- No two modules across the whole blueprint share a title.
