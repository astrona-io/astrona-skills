# Mermaid diagrams in course material

Diagrams in this series are **Mermaid fenced blocks** in the Markdown itself — no images, no
external editor, reviewable in a diff, rendered by GitHub and by the Astrona reader.

A diagram earns its place when it shows something prose cannot hold in one view: a flow, an
ordering, a topology, a state change, a precedence rule. A diagram that restates a bullet list
is noise. The blueprint already decided which diagrams a module gets and what each one shows —
build those, and add one only when writing reveals a mechanism the plan missed.

## Choosing the form

| Blueprint `type` | Mermaid header | Use it for |
| --- | --- | --- |
| `flowchart` | `flowchart TD` / `flowchart LR` | architecture, component relationships, decision and precedence trees |
| `sequence` | `sequenceDiagram` | a request, packet or handshake crossing components in time |
| `state` | `stateDiagram-v2` | a lifecycle: the states an object moves through and what triggers each move |
| `er` | `erDiagram` | resource/data relationships where cardinality is the point |
| `gantt` / `timeline` | `gantt` / `timeline` | phase ordering where duration matters (rare) |

`TD` (top-down) for layering and hierarchy; `LR` (left-right) for a pipeline the reader reads as
a sequence of stages.

## House style

```mermaid
flowchart TD
    A["ClusterPolicy (cluster-scoped)<br/>or Policy (namespace-scoped)"] --> B["spec.rules[]"]
    B --> C["match<br/>(required: which resources this rule sees)"]
    B --> D["exclude<br/>(optional: carve-outs from match)"]
    B --> E["exactly one action:<br/>validate | mutate | generate | verifyImages"]
```

- **Always quote node labels** — `A["text"]`. An unquoted label containing `(`, `:`, `[`, `{`,
  `,`, `#` or a reserved word breaks the parse, and the reader sees raw source.
- `<br/>` for line breaks inside a label. Never a literal newline.
- Short single-letter or short-word node ids; the label carries the meaning.
- **Keep it under ~12 nodes.** A diagram that needs more is two diagrams, or is really a table.
- Label the edges when the edge is the point: `A -->|"denied: no matching rule"| B`.
- No colors, no `style`/`classDef`, no theme directives — they fight both light and dark themes
  and add nothing the label cannot say.
- One idea per diagram, and the surrounding prose must already have named every term in it. A
  diagram is a summary of something just explained, never the first appearance of a concept.
- After the diagram, one sentence naming what the reader should take from it. Never leave a
  diagram to speak for itself — a reader who misreads it has no way to check.

Sequence diagrams:

```mermaid
sequenceDiagram
    participant W as Workload
    participant A as istio-agent
    participant C as istiod (CA)
    W->>A: start, request certificate
    A->>C: CSR with service account token
    C-->>A: signed certificate (SVID)
    A-->>W: certificate via SDS
```

- Declare participants explicitly with `as` aliases so the labels stay short.
- `->>` for a request, `-->>` for the response. Keep the direction consistent across the course.
- `Note over X,Y: ...` for a condition that applies to a span of the exchange, sparingly.

State diagrams:

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Active: admission webhook accepted
    Active --> Rejected: policy changed to enforce
    Rejected --> [*]
```

- Every transition is labelled with **what triggers it**. An unlabelled arrow teaches nothing.

## Pitfalls that show up as broken renders

- An unquoted label containing `(` or `:` — the most common breakage by far.
- A stray blank line inside the fenced block in some renderers; keep the block tight.
- Semicolons at line ends: legal, inconsistent with the rest of the course — leave them out.
- Markdown inside a label (`**bold**`) does not render. Say it in the prose instead.
- Very wide `LR` diagrams scroll horizontally on a phone. Prefer `TD` past ~6 nodes in a row.

## Checking

```
scripts/check_diagrams.py <course-root> [--only <section-id>]
```

Verifies that every diagram planned in the blueprint exists in that module's files, that each
mermaid block declares a known diagram type, that labels with special characters are quoted, and
warns on blocks over ~12 nodes or with no following explanation sentence.
