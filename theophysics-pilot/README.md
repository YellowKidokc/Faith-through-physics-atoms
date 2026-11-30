# Theophysics Pilot — Categorization + Corpus/Canon Graph Stack

This is the **categorization layer** for the Theophysics canonization stack. It reads markdown papers, validates yellow-pill frontmatter, maintains a typed **canon graph**, and builds a disposable **corpus graph** for auto-extracted entities, triples, and embeddings.

The existing `D:/React/theophysics/Canonization` project remains the **governed admission workflow**. This pilot feeds validated candidates upward; it does not replace admission events.

## Quick start

```bash
cd theophysics-pilot

# 1. Install dependencies
pip install -e ".[test]"

# 2. Start Postgres (pgvector is recommended but not required for the pilot)
#    Default connection: postgresql://postgres:postgres@localhost:5432/theophysics_pilot
#    Override with TP_DATABASE_URL, for example:
#    export TP_DATABASE_URL="postgresql://postgres@localhost:5433/theophysics_pilot"
#
#    On Windows/Git Bash, start the local pilot instance in the background:
#      "C:/Program Files/PostgreSQL/17/bin/postgres" -D "theophysics-pilot/.pgdata" -p 5433 > theophysics-pilot/.pgdata/pg.log 2>&1 & disown

# 3. Apply migrations
python -c "from db.client import apply_migrations; apply_migrations()"

# 4. Validate fixtures
python -m validators.cli fixtures

# 5. Run Flow A (pill ingestion)
cocoindex update flows/flow_a_pill_ingestion.py

# 6. Run Flow B (corpus extraction + link proposals)
cocoindex update flows/flow_b_corpus_extraction.py

# 7. Query the graph
python -m queries.graph --paper https://faiththruphysics.com/id/paper-habermas-ch03
python -m queries.graph --series https://faiththruphysics.com/id/series-resurrection-evidence
python -m queries.graph --class claim --layer theology --status unread

# 8. Run tests
export TP_DATABASE_URL="postgresql://postgres@localhost:5433/theophysics_pilot"
pytest tests/ -q
```

## Project layout

```
theophysics-pilot/
├── schema/
│   ├── theophysics.yaml          # LinkML schema (node types, edges, enums)
│   └── generated/
│       ├── theophysics.jsonschema.json
│       └── theophysics_pydantic.py
├── db/
│   ├── client.py                 # Postgres connection + migration helpers
│   └── migrations/
│       ├── 001_pilot.up.sql
│       ├── 001_pilot.down.sql
│       ├── 002_category_graph.up.sql
│       └── 002_category_graph.down.sql
├── flows/
│   ├── flow_a_pill_ingestion.py  # Markdown → validated pills → canon graph
│   └── flow_b_corpus_extraction.py # Markdown → chunks/entities/triples → proposals
├── validators/
│   ├── pill_parser.py            # Frontmatter parser + Pydantic validator
│   └── cli.py                    # `python -m validators.cli <path>`
├── queries/
│   └── graph.py                  # Graph query CLI
├── fixtures/                     # pilot markdown files + 1 broken file
├── tests/
│   ├── test_gates.py             # Gate 1/2/3 tests
│   └── test_queries.py           # Query-layer tests
├── REPORT.md
├── BUILD_NOTES.md
└── README.md
```

## Core rule: two graphs, never merged

- **Canon graph** (`canon_nodes`, `canon_edges`): typed, validated, holds rulings. Populated ONLY from yellow pills.
- **Corpus graph** (`corpus_entities`, `corpus_triples`, `corpus_chunks`): auto-extracted, disposable, may be wrong.
- **Bridge** (`link_proposals`): one-direction proposals from corpus entities to canon nodes. A proposal becomes a real link only by explicit acceptance.

## pgvector note

The pilot migration auto-detects whether the `vector` extension is installed. If pgvector is available, embeddings are stored as `VECTOR(384)` with an `ivfflat` index. If not, embeddings fall back to `JSONB` and similarity is computed in Python. Production deployments should install pgvector to get native vector indexes.

## Adding a node type later

1. Add the class to `schema/theophysics.yaml`.
2. Add the corresponding Pydantic class to `schema/generated/theophysics_pydantic.py` and include it in the `CanonNode` union.
3. Regenerate JSON Schema: `python -c "from schema.generated.theophysics_pydantic import YellowPill; import json; json.dump(YellowPill.model_json_schema(), open('schema/generated/theophysics.jsonschema.json','w'), indent=2)"`.
4. Add a migration to alter `canon_nodes.node_class` CHECK constraint.
5. Update `_node_payload` in `flows/flow_a_pill_ingestion.py` if the new class has extra slots.
6. Add a fixture and gate test.

## Environment variables

| Variable | Default | Purpose |
|---|---|---|
| `TP_DATABASE_URL` | `postgresql://postgres:postgres@localhost:5432/theophysics_pilot` | Postgres connection |
| `RETHINKDB_URL` | unset | Optional RethinkDB fan-out target (phase 2) |
