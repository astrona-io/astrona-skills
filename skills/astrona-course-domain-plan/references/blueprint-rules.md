# How to decompose a domain

The blueprint is the only place where curriculum design happens. Everything downstream is
execution. Get the cut wrong here and no amount of good prose fixes it.

## A section is a competency cluster

Ask: *could a single exam scenario reasonably test this whole section at once?* If yes, it is a
section. If the answer needs "well, it depends which half", it is two.

Signals a section is wrong:

- Its title is a product's feature list ("Everything about PeerAuthentication").
- Its modules have no dependency on each other — that is a folder, not a section.
- It cannot be given one capstone without the capstone becoming three unrelated tasks.

Sizing: 3–6 sections for a domain worth 20–30% of an exam. A 100% single-domain course
(the whole certification) still fits in 4–6 — push depth into modules and deep-dive parts,
not into more sections.

## A module is one thing the reader can do afterwards

Write the module title as the action first, then shorten it: *"prove which identity a workload
presents"* → **Inspect Workload Identity And Certificates**. If you cannot write the action,
you have a topic, not a module.

- 1–4 modules per section. Four is a lot; three is the comfortable maximum.
- A module ends up as a landing `course.md` plus 2–4 deep-dive parts. If the outline has 8+
  beats, it is two modules.
- A module with a single beat is not a module — fold it into its neighbour.

## Ordering

Order by **dependency**, not by exam taxonomy:

1. The thing every later section matches on or configures against comes first (identity before
   authorization, objects before controllers, the data model before the CLI that edits it).
2. Observation before change: a module that teaches how to *read* the current state precedes the
   module that changes it.
3. Procedures on live systems come after both, because they need the reading and the changing.
4. Anything that reuses everything (a new mode, a new dataplane) goes last.

`curriculum_item` maps each section back to the exam's own taxonomy, so the taxonomy never has
to distort the teaching order. State this explicitly in the root README when items end up
non-contiguous.

## Objectives

4–7 per module, each one a thing you could put in a lab and grade:

- **Good:** "Convert a certificate SAN into an AuthorizationPolicy `principals` value."
- **Good:** "Name which of two overlapping policies wins, and why."
- **Bad:** "Understand mTLS." — not observable, not gradeable, not a plan.

Objectives are the contract for the whole pipeline: the course.md stub lists them, build writes
prose against them, the quiz questions them, the lab grades them. A vague objective produces a
vague module three phases later.

## Playgrounds

Every playground description answers: **what must already exist so the reader can see the thing?**
That means naming the pre-installed components, the namespaces/hosts/disks, and the *deliberate
variation* — the workload with a different service account, the unencrypted caller, the unpartitioned
second disk. Without the variation there is nothing to observe and the "Try it" checkpoints become
`kubectl get` with no payoff.

State what must **not** be there too ("no policy of any kind yet"), because that is usually what
makes the first checkpoint meaningful.

## Capstones

One per section, combining every module in it into one scenario a competent reader can finish in
20–40 minutes. A capstone that exercises only the last module is a module lab in the wrong place.

## Quizzes

Section quiz: scenario-based, drawn from the section's objectives, no recall trivia. The final
domain quiz spans every section and is the exam simulator. Both are generated in phase 3 by
`astrona-course-generate-assessment` — here you only decide whether they exist and note any
coverage the user specifically wants tested.

## Extending an existing course

- Read the existing `astrona.yaml` and at least one existing section README first. Match titling,
  voice and module sizing; do not introduce a second house style into one repo.
- Continue the numbering. Never renumber, retitle or re-scope an existing section to make a new
  one fit — if the new material overlaps existing modules, say so and let the user decide.
- Record every existing section id under `existing.sections` so scaffold refuses to collide.
