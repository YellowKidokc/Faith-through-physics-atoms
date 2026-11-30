# Pilot Report — Theophysics Canonization Stack

## What converged

- **Two-graph architecture is implemented.** `canon_nodes`/`canon_edges` hold rulings; `corpus_entities`/`corpus_triples`/`corpus_chunks` hold auto-extracted material.
- **LinkML schema with 12 node types** (the original six plus `paper`, `source_document`, `series`, `domain`, `topic`, `framework`) and typed category edges is defined and validated.
- **17 valid fixtures + 1 broken fixture** were created, including a Habermas-chapter category slice with paper, series, domain, topic, and claim nodes.
- **CocoIndex Flow A** watches markdown, validates yellow pills, and upserts canon nodes/edges into Postgres.
- **CocoIndex Flow B** chunks markdown, embeds chunks, extracts stub entities/triples, and proposes links from corpus entities to canon nodes.
- **Pill validation CLI** works: `PYTHONPATH=. python -m validators.cli fixtures`.
- **Graph query CLI** works: `PYTHONPATH=. python -m queries.graph --paper <id>`, `--series <id>`, `--domain <id>`, and class/layer/status filters.
- **All gates now pass against a real Postgres instance** on `localhost:5433`:
  - Gate 1: all valid fixtures parse; the broken fixture fails loudly.
  - Gate 2: canon graph populated with 17 nodes, 9 classes, and 9 edges.
  - Gate 3: corpus graph populated with 49 entities, triples, and 37 pending link proposals.
  - Query-layer tests: paper/series/domain overviews return the expected linked nodes.

## What required workarounds

- **pgvector was not available** on the Windows Postgres 17 installation. The migration now auto-detects pgvector and falls back to `JSONB` embeddings when it is absent.
- **The existing Postgres service on port 5432** used an unknown password and could not be restarted without admin rights, so a fresh data directory (`theophysics-pilot/.pgdata`) was initialized and started on port 5433 with `trust` authentication.
- **Flow B proposal generation** initially produced zero proposals because it ran before `store_corpus` calls committed. Proposals are now generated per-source-file inside `store_corpus`.
- **Flow A date serialization** failed because Pydantic `model_dump()` returns `date` objects. `_node_payload` now uses `model_dump(mode="json")` for JSON-safe output.
- **Edge target missing** in fixtures caused FK violations. Added `00_law_01_gravity_grace.md` as the referenced node and moved the broken fixture to `fixtures/broken/`.

## Schema changes the fixtures forced

- Added `class` discriminator to the Pydantic model so the YAML frontmatter can declare `class: work | claim | ...` as specified.
- Renamed edge slot from `type` to `edge_type` to avoid YAML/Pydantic reserved-word issues while keeping the schema clear.
- Stored URI-like fields as strings because the local LinkML Pydantic generator could not handle `uriorcurie`/`uri` ranges.
- Made the migration pgvector-conditional so the pilot can run on stock Postgres.

## Relationship to existing `D:/React/theophysics/Canonization`

This pilot is the **categorization/graph layer** that feeds candidates upward. The existing project remains the **admission/workflow layer**. A future transformer will map pilot `canonized` nodes into the existing `canonization-record.schema.json` format.
