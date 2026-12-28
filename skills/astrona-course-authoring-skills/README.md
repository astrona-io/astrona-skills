# astrona-course-authoring-skills

Umbrella router for the Astrona course-authoring family. It holds no workflow of its own — invoke
it when you are not sure which skill owns the task, and it points you at the right one.

```sh
/astrona-course-authoring-skills        # "I want to add a whole new domain" → tells you the pipeline
```

## The two ways in

**A whole course or a whole domain** — three phases, in order, each one stoppable:

```sh
/astrona-course-domain-plan <domain>   # → .astrona/blueprint.yaml, you approve it
/astrona-course-domain-scaffold        # → tree, astrona.yaml, READMEs, course.md stubs
/astrona-course-domain-build           # → playgrounds, prose, diagrams, labs, quizzes
```

**One artifact** — go straight to the skill:

| You want | Skill |
| --- | --- |
| A chapter written or rewritten | `/astrona-course-expand-material <section> <module>` |
| A long module split into layered parts | `/astrona-course-deep-dive <section> <module>` |
| A lab or a playground | `/astrona-course-lab create lab\|playground <section> <module>` |
| A lab's question / solution docs rewritten | `/astrona-course-lab-docs <lab path>` |
| An unguided challenge | `/astrona-course-create-challenge` |
| A quiz or knowledge check | `/astrona-course-generate-assessment` |
| A technical accuracy review | `/astrona-course-review-accuracy` |

Phase 3 of the pipeline calls these same skills for you — it does not replace them.

## Rules the router enforces

- Only one sub-skill is loaded per task; they are not preloaded together.
- Single module, single chapter, single lab → the direct skill. The pipeline is for a whole
  section or a whole domain.
- Diagrams are Mermaid in the Markdown, house style in
  `astrona-course-domain-build/references/diagrams.md`.
- Nothing is reported as run, booted or validated unless it actually was.

Each sub-skill folder has its own `README.md` with the full walkthrough and its scripts.
