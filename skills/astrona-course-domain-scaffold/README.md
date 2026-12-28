# astrona-course-domain-scaffold

**Phase 2 of 3.** Turns an approved `.astrona/blueprint.yaml` into a real repo — directories,
`course.md` stubs, READMEs, quiz stubs and the `astrona.yaml` manifest. **No teaching prose.**

```
/astrona-course-domain-plan      →  .astrona/blueprint.yaml
/astrona-course-domain-scaffold  →  tree + astrona.yaml + READMEs + course.md stubs   ← you are here
/astrona-course-domain-build     →  playgrounds, prose, diagrams, labs, quizzes
```

## How to use it

From the course repo, once the blueprint is approved:

```sh
cd ~/Developer/astrona.io/astrona-traning-series/ATS017
/astrona-course-domain-scaffold
```

It dry-runs first, shows you the action list, then writes. There is nothing to answer unless the
repo already has hand-maintained READMEs.

Or run the scripts yourself:

```sh
S=~/.claude/skills/astrona-course-domain-scaffold/scripts
$S/scaffold_course.py . --dry-run     # see what would happen
$S/scaffold_course.py .               # directories, stubs, READMEs
$S/sync_manifest.py .                 # create or append astrona.yaml
$S/check_course_tree.sh .             # verify it hangs together
```

## What lands on disk

```
sections/section-010/
├── README.md                 # section map — modules, playground and lab run commands
├── quiz.md                   # coverage stub for phase 3
├── capstone/labs/            # empty; the lab itself is built in phase 3
├── module-01/course.md       # stub: H1, playground callout, objectives, outline, diagram slots
└── module-02/course.md
sections/final-domain-quiz.md
astrona.yaml                  # manifest
README.md                     # course landing page + curriculum table
```

A stub `course.md` holds only what the blueprint already decided:

```markdown
# Inspect Workload Identity And Certificates

<!-- astrona:playground -->
> [!NOTE]
> This module has a playground — a throwaway environment to run the commands in.
> ```bash
> astrona run --git ssh://git@github.com/astrona-io/ATS017.git -c sections/section-010/module-01/playground
> ```

## Learning objectives
- Name the SPIFFE URI parts and say which Kubernetes object each comes from
…

## Outline
- What identity a proxy actually presents
…

## Diagrams planned
<!-- TODO(build): mermaid `sequence` — Certificate issuance from workload start to SDS delivery -->
```

Phase 3 replaces the Outline and the TODO markers with real material.

## Re-running is expected

Nothing you wrote is ever lost:

| File | Re-run behaviour |
| --- | --- |
| `course.md`, `quiz.md`, `final-domain-quiz.md` | **skipped** once they exist — never overwritten |
| section `README.md`, root `README.md` | regenerated **only** while the `<!-- astrona:generated … -->` marker is present; otherwise left alone and the new table rows are printed for you to paste |
| `astrona.yaml` | append-only; existing entries are never rewritten or reordered |

**Run it again at the end of phase 3.** Playgrounds, labs and deep-dive parts only appear in the
manifest once they exist on disk, and the READMEs turn their placeholder lab paths into real links
on that second pass.

To take a generated README over by hand, delete its `<!-- astrona:generated … -->` line.

## Extending an existing course

Same command. The blueprint lists only the new sections; the scaffold appends them to
`astrona.yaml`, and the root README table is rebuilt from the **union** of what the manifest
already has and what the blueprint adds — existing sections are not dropped.

If the repo uses the older flat `modules:` manifest (ATS007 style), `sync_manifest.py` refuses to
edit it and prints the block for you to translate by hand. That is deliberate: mangling a working
manifest is worse than a manual paste.

## Scripts

| Script | What it does |
| --- | --- |
| `scripts/scaffold_course.py <root> [--dry-run] [--force-readme]` | Directories, stubs, section + root READMEs, quiz stubs. `--force-readme` regenerates a README that lost its marker. |
| `scripts/sync_manifest.py <root> [--dry-run] [--include-planned]` | Creates a whole `astrona.yaml`, or appends missing sections. `--include-planned` emits paths for work not done yet (the tree check will then flag them). |
| `scripts/check_course_tree.sh <root>` | Manifest parses, every `path:` exists, every module dir has a `course.md`, no unreferenced course/quiz files, section README links resolve, code fences balanced. |
| `scripts/blueprint_lib.py <root>` | Shared loader; run it alone to print a blueprint summary. |

`references/repo-layout.md` is the full contract — tree, manifest schema, generated vs authored
files.

## Troubleshooting

| Symptom | Cause / fix |
| --- | --- |
| `FAIL astrona.yaml references missing path` | You used `--include-planned`, or a directory was deleted. Re-run `sync_manifest.py` without the flag. |
| `warn not referenced in astrona.yaml` | A file exists that the manifest does not list — run `sync_manifest.py`. |
| `keep  README.md` | The README is hand-maintained (no marker). The script printed the rows to paste in. |
| `ERROR: existing astrona.yaml uses the flat `modules:` schema` | Old-style repo; paste the printed block in that file's own shape. |
| Stubs came out wrong | The blueprint is wrong. Fix `.astrona/blueprint.yaml` and re-run — do not hand-edit stubs. |
