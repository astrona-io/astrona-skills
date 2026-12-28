# astrona-skills — working in this repo

This repo **authors Agent Skills**. It contains no application code. Each folder under `skills/`
is one skill, symlinked into `~/.claude/skills/` by `just install`, so an edit here is live in the
next Claude Code session — there is no build and no copy step.

## Layout

```
skills/<skill-name>/
├── SKILL.md      # required — YAML frontmatter (name, description) + the agent's instructions
├── README.md     # human docs: what it does, how to run it, what the scripts are
├── .gitignore    # OS cruft, __pycache__, and any runtime output the skill could generate here
├── references/   # docs the agent reads on demand (progressive disclosure)
├── scripts/      # deterministic helpers — validators, scaffolders, checkers
└── assets/       # templates and fixtures the skill copies or fills in
```

`name:` in the frontmatter **must** equal the folder name — that is the slash command.

## The skill families here

- **Course pipeline (3 phases, run in order):** `astrona-course-domain-plan` →
  `astrona-course-domain-scaffold` → `astrona-course-domain-build`. Phase 1 designs a blueprint,
  phase 2 materialises the tree, phase 3 drives the single-artifact skills to fill it in.
- **Single artifact:** `astrona-course-expand-material`, `astrona-course-deep-dive`,
  `astrona-course-lab`, `astrona-course-lab-docs`, plus the unversioned
  `astrona-course-create-challenge`, `astrona-course-generate-assessment`,
  `astrona-course-review-accuracy` that still live only in `~/.claude/skills/`.
- **Router:** `astrona-course-authoring-skills` — a table pointing at the right sub-skill. Update
  its table whenever a skill is added, renamed or removed.

## Conventions for writing a SKILL.md

- **Write to the agent, not about the skill.** Imperative instructions, numbered phases,
  explicit stop points.
- **Description is the trigger.** One or two sentences naming what it does, when to use it, and —
  critically — what it is *not* for, so it does not collide with a sibling skill. Every existing
  description ends with a "do not use for …" clause; keep that.
- **Progressive disclosure.** `SKILL.md` stays scannable; depth goes in `references/*.md` that the
  skill tells the agent to read at the moment it is needed.
- **Prefer a script over prose** whenever the work is deterministic (generating files, validating
  structure). Prose for judgement, scripts for mechanics. Say plainly in `SKILL.md` that the
  script is to be run, not hand-simulated.
- **Every skill that produces a file ships a validator** and tells the agent to run it and resolve
  every error before reporting done.
- **Never claim work happened that did not.** Repeat that instruction in each skill's report
  section — it is the one failure mode that quietly corrupts course material.
- Relative paths inside a `SKILL.md` resolve against that skill's own folder. Cross-skill paths
  are written as `~/.claude/skills/<other-skill>/scripts/…`.

## Conventions for scripts

- `python3` with the standard library plus `PyYAML`, or `bash`. Nothing else is assumed present.
- A missing `PyYAML` or `python3` exits 2 with a one-line install hint, never a traceback.
- Exit codes: `0` success, `1` the thing being checked has problems, `2` bad arguments or an
  unreadable input.
- Output is line-oriented and greppable: `ok` / `warn` / `FAIL` / `error`, one finding per line,
  then a summary line.
- Anything that writes into a course repo is **idempotent** and never overwrites authored prose.
  Generated files carry an `<!-- astrona:generated <kind> -->` marker; deleting the marker is the
  supported way for a human to take the file over.
- `--dry-run` on anything that writes more than one file.

## What these skills write into a course repo

Course repos (`astrona-traning-series/ATS0NN`) are laid out as
`sections/section-0N0/module-0M/` with an `astrona.yaml` manifest. Two manifest schemas are in
the wild: the current `sections: → modules: → content:` shape (ATS015) and an older flat
`modules:` shape (ATS007). New work targets the current shape; tooling must detect the old one
and refuse to rewrite it rather than mangling it.

The pipeline keeps its own state in the course repo, committed:
`.astrona/blueprint.yaml` (design) and `.astrona/build-state.yaml` (progress).

Diagrams in course material are **Mermaid blocks in the Markdown** — house style lives in
`skills/astrona-course-domain-build/references/diagrams.md`.

## Testing a change

There is no test suite. Exercise a changed script against a throwaway course root before
claiming it works:

```sh
just install                      # symlinks are live immediately after this
mkdir -p /tmp/ATS999/.astrona     # then a blueprint, then run the phase scripts against it
```

Run the validators on their own assets too — `validate_blueprint.py` against
`assets/blueprint-template.yaml` must pass.

## Commits

Conventional-commit style, matching the existing history (`Patch the skill`, `adding a expand-material skill`
are the older loose style — new commits should be `feat:` / `fix:` / `docs:` scoped to the skill
folder). Do not commit unless asked.
