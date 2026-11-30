# Theophysics Knowledge Graph — UI/Navigation Vision

**Status:** DRAFT — original-idea capture  
**Date:** 2026-09-27  
**Scope:** Phase-2+ UX direction for the Theophysics canonization stack. This doc is not an implementation spec; it preserves the navigation and information-architecture vision discussed for the knowledge graph so the design does not get lost while the pilot hardens the data layer.

---

## One-sentence vision

The knowledge graph is the primary doorway into the corpus. A reader starts at a single radial map, zooms through categories (papers, claims, evidence, series, domains), compares items side-by-side, opens a paper, and finally reaches the smallest unit of governed truth — the atom/truth node. Every level is backed by the same two-graph system (canon + corpus) and the same yellow-pill metadata.

---

## What inspired this

The RUBRIC Agentic OS breakdown describes a radial ring UI: a central knowledge graph with category rings around it. Clicking a ring node zooms into that category, and each zoom reveals a more focused ring. That maps cleanly onto the Theophysics corpus because the material already has a natural hierarchy:

- **Whole corpus** (all works, all claims)
- **Categories / territories** (physics, information, consciousness, theology — the four axes)
- **Series / frameworks / domains** (e.g., Hebun/Zanabun comparisons, Law 8 demotion, isomorphism series)
- **Individual papers / works**
- **Atomic claims and evidence**
- **The truth node** — the most condensed, governed unit of meaning

The ARMS framework adds a useful memory analogy:

| ARMS memory level | What it means for us | Current implementation |
|---|---|---|
| Level 1 — Flatbag | Raw files dumped in folders | `_INBOX_HARVEST_TRUTH_CARDS/`, export folders, unprocessed markdown |
| Level 2 — Tree of Apps | Hierarchical categories and tags | Folder structure, frontmatter tags, domain/series fields |
| Level 3 — Closed Optimal Knowledge | Fully connected graph where every node relates to every other | `canon_nodes` + `canon_edges` (validated) and `corpus_entities` + `corpus_triples` (auto-extracted) |

The pilot already builds Level 3 in the database. This doc describes how a reader should *move through* it.

---

## The drill-down levels

```text
Level 0 — RADIAL RING (center)
    ┌─────────────────────────────────────────────┐
    │  domain · series · framework · topic · crossing │
    └─────────────────────────────────────────────┘
            click a category box
                    ↓
Level 1 — CATEGORY SHELF / OVERVIEW
    papers/series in that category + statistics + grades
            click a paper or series
                    ↓
Level 2 — PAPER/SERIES OVERVIEW
    tiered dependency graph of the nodes inside that paper/series
    (drawer + reader + knockout cascade — the oneaxiom_engine shape)
            click a node
                    ↓
Level 3 — ATOM / TRUTH NODE
    top half: rendered atomic claim
    bottom half: metadata / grade / status / edges / sources
```

**Comparison between papers** sits above the radial ring as a separate analysis mode; it is not part of the normal drill-down.

Each level is still a graph, not a page. Nodes are clickable. Edges are visible on demand. The deeper you go, the more the UI splits between **meaning** (the content) and **mechanism** (the metadata, grades, contracts, and rulings).

---

## Level-by-level mapping to pilot tables

| Zoom level | What the user sees | Canon graph (rulings) | Corpus graph (auto-extracted) | Bridge |
|---|---|---|---|---|
| 0 — Center | Radial ring of categories | `canon_nodes` of class `domain`, `series`, `framework`, `topic`, `crossing`, filtered by `status` | Keyword hints only, never rendered as canon | `link_proposals` (pending) |
| 1 — Category shelf | Papers/series in the chosen category + statistics | `paper`, `series`, `domain` nodes; `paper_in_series`, `paper_in_domain` edges | `corpus_triples` like `<paper> mentions <topic>` | Accepted proposals surface related corpus entities |
| 2 — Paper/series overview | Tiered dependency graph of nodes inside the paper/series | `paper_has_claim`, `claim_in_domain`, `topic_tagged`, `crosses` edges | Similarity scores between chunks; extracted entities | Proposed analogies show confidence |
| 3 — Atom / truth node | Condensed claim + grade/status/edges | `class: claim` with `statement`, `grade`, `status`, `edges` | Related extracted mentions | Accepted `link_proposals` |
| *(separate)* | Paper-vs-paper comparison | `analogous_to`, `contradicts`, `supports`, `challenges` edges | Chunk-level similarity | Proposed analogies with confidence |

Important rule carried over from the pilot: **corpus material never enters the canon graph without a pill and a human ruling.** The UI can *show* corpus suggestions — grayed out, labeled "auto-extracted" — but the canon layer (colored nodes, grades, contracts) stays pill-driven.

---

## The atom / truth node layout

The smallest unit of the graph is the atom. It is the interface version of a yellow pill:

```text
┌────────────────────────────────────────────┐
│  ATOM: "Consciousness is not epiphenomenal" │
│  Grade: C2  |  Status: canonized            │
│  Layer: consciousness                       │
└────────────────────────────────────────────┘
┌────────────────────────────────────────────┐
│  Sources  |  Edges  |  Aliases  |  Contract │
│  • source.md                                │
│  derives → work/xyz                         │
│  supports → claim/abc                       │
│  contradicts → claim/def (open)             │
└────────────────────────────────────────────┘
```

Top half = what is true. Bottom half = why we believe it is true. This matches the user's existing atom-page concept: half the page reveals the knowledge, the other half is the metadata sheet that updates as you move between atoms.

---

## Three access tiers

The same graph data can be rendered at three protection levels:

1. **Public tier** — canonized nodes only, no disputes, no private testimony, no blocked overclaims.
2. **Password-protected tier** — the full canon graph including disputed, retired, and source-material nodes; useful for reviewers and close collaborators.
3. **Framework / backside tier** — corpus graph, link proposals, sync state, and administrative tooling. This is the "engine room" and should not be public.

The tiers are views on the same Postgres data, not separate databases. Permission logic lives in the query layer, not in the graph schema.

---

## Category groupings implemented in the pilot

The pilot now has twelve node classes:

- Original six: `work`, `claim`, `receipt`, `testimony`, `crossing`, `block`.
- Category six: `paper`, `source_document`, `series`, `domain`, `topic`, `framework`.

Edges implemented:

- `paper_has_claim` — paper → claim
- `paper_in_series` — paper → series
- `paper_in_domain` — paper → domain
- `claim_in_domain` — claim → domain
- `series_contains` — series → paper (reverse lookup)
- `domain_contains` — domain → paper/claim (reverse lookup)
- `framework_governs` — framework → node
- `topic_tagged` — node → topic
- `source_for` — source_document → node

These were introduced with a Habermas-chapter fixture that needed paper/series/domain navigation, following the pilot's "fixtures force schema growth" rule.

---

## How pills make the graph live

A yellow pill in a markdown file is not just metadata — it is the node's existence claim:

```yaml
---
canon:
  id: https://faiththruphysics.com/id/claim-xyz
  class: claim
  title: Consciousness is not epiphenomenal
  statement: "..."
  layer: consciousness
  grade: C2
  status: canonized
  edges:
    - {edge_type: supports, target: https://faiththruphysics.com/id/work-abc}
---
```

If the pill is absent, the file still flows through the corpus graph (chunks, entities, triples), but it has no canon identity. If the pill is present and valid, the node appears in the graph at the appropriate zoom levels. This is the "one-way relationship" the user described: **no pill, no canon node; with a pill, the framework becomes live.**

---

## Open questions and next steps

1. Should the center graph be force-directed or strictly radial? Radial matches the video; force-directed may scale better.
2. What statistics belong on the Level 1 category shelf? Node counts, average grade, and status breakdown are the obvious first three.
3. Should the atom node's bottom sheet be editable inline, or should edits go back to the markdown pill? Pilot rule: the pill is the source of truth; inline edits must write back to the pill file.
4. When do we wire RethinkDB for real-time sync? The migration already emits `canon_delta` LISTEN/NOTIFY events; a small consumer can mirror them to RethinkDB when needed.
5. Paper-vs-paper comparison is a hard, separate mode. It needs similarity metrics and a dedicated UI; do not fold it into the normal drill-down.

---

## Relationship to existing work

- `theophysics-pilot/` (this folder) — the categorization/graph layer being built now.
- `D:/React/theophysics/Canonization` — the governed admission workflow. The pilot feeds `canonized` nodes upward; it does not replace admission events.
- The existing atom HTML + mind-map components in `D:/GitHub/Faith-through-physics-atoms`, especially `oneaxiom_engine.html` — the candidate rendering target for Level 2 (paper/series overview).

---

## One-line guardrails

- Canon graph = rulings. Corpus graph = suggestions. Never merge them in the UI without a visual distinction.
- Every zoom level must be answerable by a single SQL query (or a small set of joins) against the pilot tables.
- No UI feature is added until a fixture proves the underlying node/edge type is needed.
