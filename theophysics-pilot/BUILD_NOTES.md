# Build Notes — Theophysics Pilot

## Decisions made during build

### 1. LinkML Pydantic generation

`linkml generate pydantic` failed on the local LinkML checkout (`linkml-main`) with an exception for primitive ranges (`uri`, `uriorcurie`, and even `string`). The JSON Schema generator worked correctly.

**Choice:** Hand-translated the LinkML schema into `schema/generated/theophysics_pydantic.py` using Pydantic v2 discriminated unions on the `class` field. Validation uses the Pydantic model; downstream tooling can also use the JSON Schema if needed.

### 2. URI-like fields stored as strings

The schema declares IDs, sources, locations, and edge endpoints as strings. This is functionally equivalent to `uriorcurie` for the pilot and avoids the broken generator. JSON-LD consumers can still treat them as URIs.

### 3. Postgres as system of record; RethinkDB optional

Migrations create the canon graph, corpus graph, and `link_proposals` tables in Postgres. `canon_delta` LISTEN/NOTIFY is implemented in the migration. RethinkDB mirroring is intentionally not wired in phase 1; it is gated behind `TP_DATABASE_URL` and a future feature flag.

### 4. Flow B entity/triple extraction is a stub

Real LLM-based extraction is out of scope for the pilot. Flow B uses simple regex heuristics to demonstrate the pipeline shape. Replacing `_simple_extract_entities` and `_simple_extract_triples` with an LLM call is a drop-in change.

### 5. Flow A writes directly via asyncpg

Rather than map CocoIndex target state onto existing Postgres tables, Flow A uses a `@coco.fn` that holds the asyncpg pool in context. This keeps the migrations authoritative and avoids table-schema ownership fights with CocoIndex.

### 6. Fixture IDs are stable UUID5s from file path

Missing `id` values are minted deterministically from the source file path. The parser supports `--fix-id` to write them back.

### 7. pgvector fallback

The Windows Postgres 17 installation did not have pgvector, and installing the compiled extension to `C:\Program Files\PostgreSQL\17` required admin rights that were not available in this shell. The migration was made pgvector-optional: it uses `VECTOR(384)` + `ivfflat` index when the extension is present and falls back to `JSONB` otherwise. The Flow B code serializes embedding vectors as JSON strings for the fallback.

### 8. Local Postgres instance on port 5433

Because the existing Postgres service on port 5432 used `scram-sha-256` with an unknown password and could not be restarted without admin rights, a fresh data directory was initialized under `theophysics-pilot/.pgdata` and started on port 5433 with `trust` authentication. This instance is used for all pilot verification.

### 9. Fixture and edge-target fix

The original 10 fixtures referenced `https://faiththruphysics.com/id/law-01-gravity-grace` as an edge target, but that node was not present in any fixture, causing Flow A FK violations. A new fixture `00_law_01_gravity_grace.md` was added, and the broken fixture was moved to `fixtures/broken/` so Flows A/B exclude it. Tests were updated to expect at least 10 valid fixtures.

### 10. Flow B proposal scheduling

The first Flow B implementation called `propose_links()` after `coco.mount_each(...)`, but CocoIndex scheduled it before all `store_corpus` calls committed, producing zero proposals. Proposals are now generated per-source-file at the end of `store_corpus`, ensuring corpus entities are committed before matching.

## Decisions made during build (continued)

### 10. Foreign-key constraints on canon_edges removed in migration 002

`cocoindex.mount_each` processes files concurrently, so an edge could be inserted before its target node. The original 6-type fixtures avoided this by numbering target files lower than referencing files. With category-level edges (`paper_in_series`, `paper_has_claim`, etc.) that ordering is fragile, so migration `002_category_graph.up.sql` drops the `from_node`/`to_node` foreign keys. Integrity is still enforced by the Pydantic validator and by the query-layer tests; a dangling-edge audit can be added later.

## Known gaps for phase 2

- Real LLM entity/triple extraction in Flow B.
- RethinkDB consumer for `canon_delta`.
- Transformer from LinkML canon nodes to the existing `canonization-record.schema.json` format.
- Full dry-run plumbing inside the CocoIndex app (current preview script is a standalone parser).
- Performance: no batching in Flow A upserts.
- Native pgvector install on the system Postgres (requires admin rights on Windows).
- Dangling-edge audit now that FK constraints are removed.
