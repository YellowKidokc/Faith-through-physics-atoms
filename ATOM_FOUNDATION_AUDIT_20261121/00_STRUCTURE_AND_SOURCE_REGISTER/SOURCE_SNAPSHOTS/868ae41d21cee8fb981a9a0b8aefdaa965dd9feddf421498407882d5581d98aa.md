# CocoIndex Bridge Layer — Design Spec

**Date:** 2026-09-23  
**Project:** Faith Through Physics / Theophysics  
**Status:** Draft — pending approval

## Goal

Build an incremental bridge layer using [CocoIndex](https://cocoindex.io) that connects the fragmented sources of the Faith Through Physics corpus into a single, queryable graph of claims, proofs, evidence, arguments, and cross-domain mappings.

The bridge layer is **not** a replacement for canonization; it is the connective tissue underneath it. Canonization decides what is admitted. The bridge layer records what exists, where it came from, and how it relates to everything else.

## Success Criteria

1. `cocoindex update main` runs successfully against the first source set and produces a Neo4j graph.
2. The graph can answer Cypher queries like:
   - `MATCH (p:Paper)-[:HAS_BRIDGE]->(b:Bridge) RETURN p.title, b.source_domain, b.target_domain LIMIT 10`
   - `MATCH (c:Claim)-[:EXTRACTED_FROM]->(p:Paper) WHERE p.uuid = $uuid RETURN c`
   - `MATCH (t:TruthPredicate)-[:MENTIONS]->(e:Entity) RETURN e.value, count(t)`
3. Adding, editing, or deleting a source file triggers only the delta reprocess on the next run.
4. The pipeline code is self-contained and versioned under this repo.

## Sources (in priority order)

| Phase | Source | Location | Rationale |
|-------|--------|----------|-----------|
| 1 | Canon-store paper records | `D:/GitHub/Faith-through-physics-atoms/canon-store/papers/*.json` | Already has UUIDs, metadata, extracted atoms, and the new `bridge` array. |
| 2 | Lane 4 global claim ledger | `D:/GitHub/Faith-through-physics-atoms/_ledger/LANE4_GLOBAL_CLAIM_LEDGER.jsonl` | Event log of claim/proof/evidence atoms; gives us the core truth-bearing units. |
| 3 | YouTube transcripts | `D:/GitHub/Research-Acquisition/yt-transcript-downloader/subtitles/**/*.md` | Raw argument text to link against claims. |
| 4 | Working / Obsidian folders | `C:/Users/David/Documents/faiththruphysics.com/01_WORKING/**` | Draft papers, case files, wider phenomena. |
| 5 | Pipeline evidence / LEAN_FLOOR | `//192.168.2.50/h_hp/Desktop/___Pipeline_Done_New/One page paper API/EVIDENCE` and `.../LEAN_FLOOR` | Truth-predicate versions and floor axioms. |

This spec covers **Phase 1 and 2**. Phases 3–5 are listed for context and will each get their own plan after Phase 2 is stable.

## Target: Neo4j Knowledge Graph

Neo4j is chosen because the bridge layer is relationship-first. Vectors are useful but secondary; they can be added later as node properties or a separate vector target.

### Node types

- `Paper` — one per canon-store paper record (`uuid` PK, `handle`, `title`, `domain`, `series`, `canon_status`, `source_path`, `source_sha256`).
- `Claim` — extracted claim atom from a paper or Lane 4 ledger (`uuid` PK, `text`, `claim_class`, `lane`, `status`).
- `Proof` — a proof object linked to a claim.
- `Evidence` — a cited evidence span or source.
- `Bridge` — a cross-domain mapping from the `bridge` station (`uuid` PK, `source_domain`, `target_domain`, `mapping_type`, `confidence`).
- `Entity` — a shared concept extracted from claims/bridges (e.g. "coherence", "grace-operator").
- `TruthPredicate` — a non-canonized statement that still needs adjudication.
- `SourceFile` — the raw markdown file or transcript that supplied text.

### Edge types

- `Paper -[:HAS_BRIDGE]-> Bridge`
- `Paper -[:HAS_CLAIM]-> Claim`
- `Claim -[:HAS_PROOF]-> Proof`
- `Claim -[:HAS_EVIDENCE]-> Evidence`
- `Claim -[:EXTRACTED_FROM]-> Paper`
- `Bridge -[:BRIDGES]-> Entity` (source and target)
- `Claim -[:MENTIONS]-> Entity`
- `TruthPredicate -[:CHALLENGES | SUPPORTS]-> Claim`
- `SourceFile -[:SOURCE_FOR]-> Paper`

## Pipeline Architecture

Following CocoIndex v1: `target_state = transform(source_state)`.

```
Source A: Canon-store papers
  canon-store/papers/*.json
    -> @coco.fn(memo=True) process_paper(record)
      -> declares Paper node
      -> extracts Claim / Proof / Evidence / Bridge sub-records
      -> returns PaperTriplesAndBridges

Source B: Lane 4 ledger
  _ledger/LANE4_GLOBAL_CLAIM_LEDGER.jsonl
    -> @coco.fn(memo=True) process_lane4_event(event)
      -> dedupes by atom_uuid / keep latest event
      -> declares Claim / TruthPredicate nodes
      -> returns Lane4Triples

Graph assembly (single reconciling pass)
  list[PaperTriplesAndBridges] + list[Lane4Triples]
    -> @coco.fn build_graph(...)
      -> declares shared Entity nodes
      -> declares Claim / Proof / Evidence / Bridge / TruthPredicate nodes
      -> declares all edges
      -> links Lane 4 Claim nodes to Paper nodes when source paths match
```

Keys are stable:
- `Paper.uuid`
- `Bridge` id = hash of `(paper_uuid, source_statement, target_statement, mapping_type)`
- `Entity.value` normalized concept name
- `Claim` id = atom UUID when available, otherwise hash of `(paper_uuid, claim_text)`

## Incremental Behavior

- Canon-store paper JSONs are the source of truth.
- CocoIndex detects file changes by content/hash.
- Editing one paper reprocesses only that paper and reconciles its nodes/edges.
- Renaming or deleting a paper removes its contribution from the graph.

## File Layout

```
D:/GitHub/Faith-through-physics-atoms/bridge/cocoindex-pipeline/
├── pyproject.toml
├── .env.example
├── README.md
├── main.py          # CocoIndex app
└── schema.py        # dataclasses for nodes/edges
```

## Dependencies

```toml
dependencies = [
  "cocoindex>=1.0.0",
  "neo4j",
  "litellm",
  "instructor",
  "pydantic>=2.0",
]
```

## Local Run

```bash
cd D:/GitHub/Faith-through-physics-atoms/bridge/cocoindex-pipeline

# 1. Start Neo4j (Docker)
docker run -d -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/cocoindex --name cocoindex-neo4j neo4j:5.26-community

# 2. Configure
cp .env.example .env
# set NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD, and LLM_MODEL if needed for later phases

# 3. Install and run
pip install -e .
cocoindex update main
```

## Open Questions

1. Should the graph store full claim/proof/evidence text, or only a summary + pointer back to the JSON atom?  
   **Proposal:** store enough text to be queryable, plus a `source_uuid` pointer.
2. Should `TruthPredicate` nodes be created in Phase 2 from the Lane 4 ledger, or only after Phase 3 (working folders)?  
   **Proposal:** Phase 2 creates them from Lane 4 `current_status` values that are not `canonized`.
3. Do you want the React workbench to query Neo4j directly, or should the Python API server proxy Cypher queries?  
   **Proposal:** API server proxies Cypher to keep credentials server-side.

## Approval

Once this spec is approved, the next step is to write the implementation plan (file-by-file, tests, verification commands) before writing code.
