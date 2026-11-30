# Unified Canon Workbench — Design Spec v1.0

**POF 2828 · Faith-through-physics-atoms**
**Date:** 2026-09-23
**Status:** Draft — pending review

## 1. Intent

The project currently lives in seven or more places: the `nerve` Rust desktop app, the `API_DEEP` Python pipelines, the `CKG` pipeline, the Lean 4 extractor, the `axiom-navigator` and `from-kimi-new-app` React sites, and scattered desktop folders. This spec defines a single, durable, unified workbench with three layers:

1. **Canon Store** — the append-only, versioned, single source of truth.
2. **Nerve** — the local runtime worker that hosts the UI and runs pipelines.
3. **Website / React UI** — the single central interface for running, browsing, comparing, grading, ruling, and publishing.

The goal is: one place to work, one place to browse, one durable vault underneath, and no silent duplication or loss when pipelines are re-run.

---

## 2. Guiding principles

- **Append-only, never overwrite.** Every pipeline run, every edit, every prompt change writes a new record. Old records remain retrievable.
- **Single address per object.** Every paper, atom, declaration, and run has a UUID. It lives in exactly one canonical location; everywhere else holds a pill (thin handle + address).
- **Stop without damage.** The user can cancel any run at any time. Cancellation leaves partial outputs in a recoverable state and does not corrupt prior runs or block the next batch.
- **Prompts are data.** API prompts live in a prompt library, editable by the user, versioned with each run that uses them.
- **UI is a view of the store.** The website reads the canon store and nerve status; it does not hold private state that can diverge.
- **Templates consume JSON; JSON does not know about templates.** The JSON → HTML publisher is a separate stage with a declared contract, so the store stays clean even when publishing changes.

---

## 3. Three-layer architecture

```
┌─────────────────────────────────────────────────────────────┐
│  WEBSITE / REACT UI                                          │
│  - Home / launcher                                           │
│  - Pipeline runner                                           │
│  - Registry / knowledge graph                                │
│  - Comparison workbench                                      │
│  - Paper grader / statistics                                 │
│  - Atom editor                                               │
│  - Canon gate                                                │
│  - Template publisher                                        │
└───────────────────────┬─────────────────────────────────────┘
                        │  WebSocket + HTTP (localhost)
┌───────────────────────▼─────────────────────────────────────┐
│  NERVE (Rust agent + webview host)                           │
│  - Serves the React app locally                              │
│  - Exposes local API for pipeline control                    │
│  - Spawns Python stations as subprocesses                    │
│  - Watches inbox folders                                     │
│  - Reads/writes the canon store                              │
│  - Streams progress and logs to the UI                       │
└───────────────────────┬─────────────────────────────────────┘
                        │  plain files / JSONL / SQLite
┌───────────────────────▼─────────────────────────────────────┐
│  CANON STORE                                                 │
│  - sources/        original untouched papers/videos          │
│  - runs/           every pipeline execution, receipted       │
│  - papers/         aggregated per-paper JSON records         │
│  - atoms/          canonical atoms (candidate → admitted)    │
│  - predicates/     truth predicates (true but not canon)     │
│  - prompts/        versioned prompt library                  │
│  - templates/      HTML/JSON publishing templates            │
│  - index.sqlite    searchable index of the above             │
└─────────────────────────────────────────────────────────────┘
```

---

## 4. Canon store

### 4.1 Location and durability

The canon store is a git-backed directory inside the `Faith-through-physics-atoms` repo, at:

```
canon-store/
```

Git provides version history for free. Large binary outputs (audio, video, raw model weights) are excluded via `.gitignore` and stored by hash-addressed reference.

### 4.2 Top-level directories

| Directory | Purpose |
|---|---|
| `sources/` | Original untouched papers and transcripts. Never modified by pipelines. |
| `runs/` | One subfolder per pipeline execution, keyed by `run_<uuid>`. Contains inputs, outputs, receipts, logs. |
| `papers/` | One JSON file per source paper, aggregating the latest known state from all runs. |
| `atoms/` | Canonical claim/proof/evidence/process atoms. Subfolders by admission status. |
| `predicates/` | Truth predicates — items judged true but not admitted to canon. |
| `prompts/` | Versioned prompt library. Each prompt is a file; runs reference it by hash. |
| `templates/` | HTML and JSON templates for publishing. |
| `index.sqlite` | Searchable index updated by nerve after every run. |

### 4.3 Addressing

Every object has a UUID minted at first ingestion. Address format:

```yaml
uuid:          "8f14e45f-ceea-5d1a-9f3f-..."
handle:        "paper/temporal-direction-breakthrough"
type:          "paper"
source_path:   "canon-store/sources/..."
last_run:      "run_<uuid>"
status:        "candidate | canonized | predicate | retired"
```

See `ADDRESS_SPEC_v1.0.md` for the full addressing scheme.

### 4.4 Paper record schema

`canon-store/papers/<uuid>.json` is the aggregated record for one source. It contains:

```json
{
  "address": { "uuid": "...", "handle": "..." },
  "source": { "path": "...", "sha256": "..." },
  "metadata": { "title": "...", "author": "...", "domain": "...", "series": "..." },
  "runs": ["run_<uuid>", "run_<uuid>"],
  "latest_run": "run_<uuid>",
  "extracted": {
    "ckg": { /* CKG output */ },
    "atoms": [ /* ATOMS station output */ ],
    "axiom_nodes": [ /* AXIOM_NODES output */ ],
    "coherence_score": { /* ... */ },
    "fruits": { /* ... */ },
    "lean4": { /* ... */ },
    "master_equation": { /* ... */ },
    "paper_grader": { /* ... */ },
    "stories": { /* ... */ }
  },
  "classification": {
    "type": ["axiom", "master_equation", "story", "argument", "sermon", ...],
    "domain": ["theology", "physics", "philosophy", "science", "biology", ...],
    "register": ["FORMAL", "EMPIRICAL", "HISTORICAL", "THEOLOGICAL", ...]
  },
  "canon_status": "candidate | in_review | canonized | predicate | rejected",
  "truth_predicates": ["uuid...", "uuid..."],
  "atoms_produced": ["uuid...", "uuid..."]
}
```

Missing fields are allowed and simply render as empty in the UI.

---

## 5. Nerve as runtime agent

### 5.1 New role

Nerve is no longer a separate UI. It becomes:

- A local HTTP/WebSocket server.
- A webview host that loads the unified React website.
- A Python pipeline orchestrator.
- A file-system watcher for the inbox.
- A canon store reader/writer.

### 5.2 Local API surface

Nerve exposes these endpoints over `http://127.0.0.1:8989` (or configured port):

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/status` | GET | Current nerve state, active runs, queued jobs. |
| `/api/papers` | GET | List papers in the canon store. |
| `/api/paper/<uuid>` | GET | Full aggregated paper record. |
| `/api/run` | POST | Start one or more pipeline stations on one or more sources. |
| `/api/run/<run_id>/stop` | POST | Cancel a run. Leaves partial outputs. |
| `/api/run/<run_id>/status` | GET | Progress, logs, per-station state. |
| `/api/prompts` | GET/POST | List or update prompt library. |
| `/api/templates` | GET/POST | List or update HTML templates. |
| `/api/canon/candidates` | GET | Items awaiting human ruling. |
| `/api/canon/approve` | POST | Admit selected candidates to canon. |
| `/api/canon/predicate` | POST | Move selected candidates to truth predicates. |
| `/api/publish` | POST | Render a paper JSON through a template to HTML. |
| `/api/export/atom` | POST | Export selected atom JSON (matches Lean.html pattern). |

### 5.3 Pipeline execution model

A pipeline station is a Python script with a standard contract:

```
python station.py \
  --input <source_path> \
  --output <run_output_dir> \
  --prompts <prompts_dir> \
  --receipt <run_receipt.json> \
  --config <station_config.json>
```

Nerve:
1. Creates `canon-store/runs/run_<uuid>/`.
2. Writes `inputs.json`, `prompts_snapshot/`, `receipt.json`.
3. Spawns the station with `CREATE_NO_WINDOW`.
4. Streams stdout/stderr to the UI via WebSocket.
5. On completion, updates the paper aggregate and `index.sqlite`.
6. If stopped, marks the run `cancelled` and leaves outputs as-is.

### 5.4 Station registry

Nerve discovers stations from a registry file:

```json
[
  { "id": "ckg", "name": "CKG", "script": "CKG/run.py", "category": "ckg" },
  { "id": "atoms", "name": "ATOMS", "script": "API_DEEP/ATOMS/run.py", "category": "api_deep" },
  { "id": "axiom_nodes", "name": "AXIOM_NODES", "script": "API_DEEP/AXIOM_NODES/run.py", "category": "api_deep" },
  { "id": "coherence_score", "name": "COHERENCE_SCORE", "script": "API_DEEP/COHERENCE_SCORE/run.py", "category": "api_deep" },
  { "id": "fruits", "name": "FRUITS", "script": "API_DEEP/FRUITS/run.py", "category": "api_deep" },
  { "id": "lean4", "name": "LEAN4", "script": "API_DEEP/LEAN4/run.py", "category": "api_deep" },
  { "id": "master_equation", "name": "MASTER_EQUATION", "script": "API_DEEP/MASTER_EQUATION/run.py", "category": "api_deep" },
  { "id": "paper_grader", "name": "PAPER_GRADER", "script": "API_DEEP/PAPER_GRADER/run.py", "category": "api_deep" },
  { "id": "stories", "name": "STORIES", "script": "API_DEEP/STORIES/run.py", "category": "api_deep" }
]
```

Paths are relative to a configured `stations_root`.

---

## 6. Website / React UI

### 6.1 Home page

A launcher with cards for each major area:

- **Pipeline Runner** — run CKG / API_DEEP stations on selected sources.
- **Registry / Knowledge Graph** — browse all papers, atoms, declarations.
- **Comparison Workbench** — compare 2–3 papers or atoms side-by-side.
- **Paper Grader** — statistics, coverage, grades.
- **Atom Editor** — edit atom details with markdown + spreadsheet halves.
- **Canon Gate** — approve, predicate, reject candidates.
- **Template Publisher** — render paper JSON through templates to HTML.
- **Prompt Library** — view and edit all API prompts.
- **Run Library** — history of all pipeline runs.

### 6.2 Pipeline runner page

- Source selector: inbox folder, vault folder, or drag-and-drop files.
- Station selector: grouped by category (CKG, API_DEEP).
- Repeat count: run each station N times, each as a separate receipted run.
- Prompt selector: pick prompt version per station.
- Live status panel: per-run progress, elapsed time, current station, log tail.
- Stop button: cancels cleanly.
- Result summary: links to new run folders and updated paper records.

### 6.3 Registry / knowledge graph page

Based on `Lean.html`:

- Left rail: modules / series / domains / types.
- Center: filterable table (kind, name, namespace, lane, meaning, build, trust, lines).
- Right: detail panel with plain meaning, formal statement, links, trust findings, export button.
- Filters: search, kind, build state, lane, trust, domain, type.
- Graph view toggle: force-directed graph of papers → atoms → dependencies.

### 6.4 Comparison workbench

- Select 2–3 papers or atoms.
- Side-by-side columns showing:
  - Source text / raw statement.
  - Extracted claims.
  - Grades and scores.
  - Dependencies.
- Auto-highlight agreements, contradictions, and divergent definitions.

### 6.5 Paper grader page

- Top bar: master equation, axiom nodes, coherence score, fruits of spirit, and other extracted metrics.
- Coverage matrix: which stations have run, which fields are filled.
- Grade history: how grades changed across runs.
- Kill conditions and falsifiers.

### 6.6 Atom editor page

- Left half: editable markdown/YAML view of the atom.
- Right half: Excel-like field grid (field key, value, status, source run).
- Clicking a grid row updates the top markdown view to show that field in context.
- All edits are saved as new versions, never overwriting.

### 6.7 Canon gate page

- Queue of candidates from latest aggregation run.
- Each candidate shows: type, source, grades, supporting/contradicting evidence, kill conditions.
- Actions: **Admit to Canon**, **Move to Truth Predicates**, **Return for Revision**, **Reject**.
- Batch actions supported.

### 6.8 Template publisher page

- Select a paper JSON.
- Select a series template.
- Preview rendered HTML.
- Publish to output folder.
- Template variables are declared explicitly; missing variables render empty, never crash.

### 6.9 Prompt library page

- List all prompts by station.
- Edit in place.
- Save creates a new version with a hash; old versions remain selectable for reproducibility.

### 6.10 Run library page

- All runs with status: `running`, `completed`, `cancelled`, `failed`.
- Filter by station, source, date, status.
- Each run links to its receipt, outputs, and the paper record it updated.

---

## 7. Prompt library contract

Each prompt is a file:

```
canon-store/prompts/<station>/<prompt_id>/<version>.md
```

Example:

```
canon-store/prompts/atoms/extract-claims/v1.2.3.md
```

A prompt carries metadata in YAML front matter:

```yaml
---
prompt_id: extract-claims
station: atoms
version: 1.2.3
sha256: a667b7b0...
parent: 1.2.2
---
```

Runs snapshot the prompt by hash, so results are reproducible even if the prompt is later edited.

---

## 8. JSON → HTML template publisher

### 8.1 Template format

Templates are HTML files with Mustache-style placeholders:

```html
<div class="top-bar">
  <span>{{paper.extracted.master_equation.value}}</span>
  <span>{{paper.extracted.coherence_score.value}}</span>
</div>
<article>{{paper.source.text}}</article>
```

### 8.2 Variable declaration

Each template includes a `template.json` manifest declaring expected variables and defaults:

```json
{
  "template_id": "theology-series",
  "name": "Theology Series",
  "required": ["paper.source.text"],
  "optional": ["paper.extracted.master_equation", "paper.extracted.coherence_score"],
  "defaults": {
    "paper.extracted.coherence_score.value": "not graded"
  }
}
```

Missing optional variables render their default or empty string. Missing required variables block publish and show an error.

### 8.3 Reading levels

A template can declare multiple reading levels:

```html
<div data-level="high_school">...</div>
<div data-level="college">...</div>
<div data-level="phd">...</div>
```

The publisher renders all levels into one page with a tab switcher.

---

## 9. Stop / cancel semantics

- **Stop current station:** send SIGTERM to the Python process. If it does not exit within 5 seconds, SIGKILL.
- **Run state:** marked `cancelled`.
- **Partial outputs:** kept in `runs/run_<uuid>/outputs/`.
- **Aggregate update:** the paper record is **not** updated from a cancelled run unless the user explicitly requests a partial merge.
- **Next batch:** unaffected. Queue continues with the next queued source/station.

---

## 10. Build order

### Phase 1 — Canon store schema and nerve local API
- Define paper record schema.
- Implement `canon-store/` layout.
- Add nerve local HTTP server with `/api/status`, `/api/papers`, `/api/paper/<uuid>`.

### Phase 2 — Station registry and runner
- Add station registry JSON.
- Implement `/api/run`, `/api/run/<id>/stop`, `/api/run/<id>/status`.
- Wire one existing station end-to-end (start with `ATOMS`).

### Phase 3 — Unified React homepage and registry
- Build the launcher homepage.
- Port `Lean.html` table/registry view to React.
- Load real paper records from nerve API.

### Phase 4 — Pipeline runner and prompt library
- Build the runner UI.
- Add prompt library page.
- Support stop/resume.

### Phase 5 — Comparison, grader, atom editor
- Comparison workbench.
- Paper grader with top bar metrics.
- Atom editor with markdown + grid halves.

### Phase 6 — Canon gate and template publisher
- Candidate queue.
- Approve / predicate / reject actions.
- JSON → HTML template publisher.

### Phase 7 — Knowledge graph and polish
- Graph view.
- Search index.
- Deployment to live site.

---

## 11. Open questions

1. Should the canon store live in `D:/GitHub/Faith-through-physics-atoms/canon-store/` or in `D:/GitHub/nerve/canon-store/`?
2. Should the React website be developed in `D:/React/G_APPS/from-kimi-new-app` or a new folder?
3. Which existing station is the best first end-to-end integration target? (Recommended: `API_DEEP/ATOMS`.)
4. Do we need real-time WebSocket streaming for logs, or is polling every few seconds sufficient for the first version?

---

## 12. Related files and prior art

- `D:/GitHub/nerve/source/html/atoms/atom-builder.html` — existing atom builder UI.
- `D:/GitHub/nerve/source/html/data/Lean.html` — registry table pattern to generalize.
- `D:/GitHub/nerve/source/src/main.rs` — Rust event loop and IPC.
- `D:/GitHub/nerve/source/src/scripts.rs` — Python subprocess runner pattern.
- `D:/GitHub/nerve/source/src/canon.rs` — canon service client pattern.
- `D:/GitHub/Faith-through-physics-atoms/_docs/ADDRESS_SPEC_v1.0.md` — UUID addressing scheme.
- `D:/GitHub/Faith-through-physics-atoms/_docs/CURATOR_PASS_v1.0.md` — weekly curator proposals.
