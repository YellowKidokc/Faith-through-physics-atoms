# Station Gateway

One local API call can run selected processors from `X:\04_STATIONS` against one unchanged paper. It calls the existing Python functions in isolated worker processes. It does not move or edit station source files or process files already sitting in a station inbox.

## Start

```powershell
python mothership/tools/station_gateway.py --list
python mothership/tools/station_gateway.py
```

The server binds to `127.0.0.1:8766` by default. It is a local work surface, not a public authenticated service.

## API

- `GET /v1/stations`: 18 active top-level pipelines plus the three read-only dormant core pipelines, with availability and interface type.
- `POST /v1/analyze`: one paper text plus a list of station names. The response gives each result or an explicit blocked/failure state.
- `GET /v1/jobs/{job_id}`: retrieve the complete candidate job record from the holding area.
- `GET /v1/analyzers`: available paper measurement modules.
- `POST /v1/analyzers/{name}/analyze`: run one measurement module against one paper, returning a linked candidate job.
- `GET /v1/layers`: roles and current execution boundaries for the paper-intelligence suite folders.
- `GET /v1/script-catalog`: read-only inventory of every `.py` file in `X:\Python API`, including SHA-256, top-level functions, role, suggested paper questions, and API wiring status.
- `GET /v1/metrics-registry`: source-backed metric and question inventory grouped into text/readability, academic evidence, framework heuristics, emotion text signals, corpus graph, physics/theory, and schema/review. It includes declared output-key candidates and word-level channel definitions.

Example request:

```json
{
  "paper_id": "example-paper",
  "source_name": "example.md",
  "text": "# Example\n\nA paper's unchanged source text.",
  "stations": ["article-taxonomy-classifier", "audience-level", "summary-quad", "topbar-tagger"]
}
```

If `stations` is omitted, the gateway requests the four paper-wide rails in order: `master-equation-canon`, `axioms`, `coherence-discoherence`, and `fruits-spirit-canon`. The first three source scripts currently reside in `X:\04_STATIONS\_DORMANT`; the gateway reads them in place without moving or activating their station folders. The Fruits script is active. All four need the local NLP service, so unavailable service status is recorded on each rail rather than filled with invented analysis.

The default local measurement modules are `text-statistics` and `idea-density`. Add `linguistic-depth`, `paper-structure`, `theophysics-lexical`, `academic-markers`, `nlp-deep`, `heartbeat`, or `emotion-profile` in the `analyzers` list when wanted. `text-statistics` counts visible words, letters, characters, digits, punctuation, paragraphs, estimated sentences, word length and sentence length distributions, vocabulary, reading time, and several grade formulas when `textstat` is installed. `linguistic-depth` and `idea-density` call the existing modules in `X:\04_STATIONS\paper-intelligence-suite.station` in bounded workers. The other named modules call their existing scripts in `X:\Python API`. Their raw output and script hashes remain in `analyzer_results`; method fallbacks are labeled. Framework lexical, academic rubric, and heartbeat outputs are labeled `HEURISTIC_ONLY`, because term counts and text markers do not establish coherence, rigor, canon tier, or spiritual fruit. The emotion module is optional and describes text signals, never a person's virtue or spiritual condition.

The script catalog currently inventories 114 Python files (including the two new front-door scripts). It groups analysis candidates, prompt modules, renderers, schemas, orchestrators, and scripts that modify a vault or source. A cataloged question is a possible research question, not a callable endpoint or completed answer. Nine analyzers are wired to the paper API; remaining scripts need contract and side-effect review before execution. One source file, `render_soul_field_potential.py`, does not parse as Python and is reported as such in the catalog.

Run `python "X:\Python API\paper_metric_inventory.py" --output <directory>` to export the registry JSON, a readable question/metric inventory, and a reusable prompt pack. The registry currently includes 114 scripts because this inventory CLI and the API launcher were added to the original folder. It inspects code without running those scripts. Static keys are candidates, not guarantees that a runtime produced a value. Word-level model scores copied from sentences are identified as such in the readable inventory.
The focused inventory includes 36 producer scripts and 296 distinct script/field question pairs. This count is of statically declared field names, not 296 validated measurements. The 14 word-level channel families are listed separately because many are generated dynamically from anchor dictionaries.

The active scripts in folders 07–11 match the versions in the supplied `X:\#recycle` paths by SHA-256. The gateway reads active source scripts. Folder 07 builds a graph from multiple paper rows, 11 renders a full snapshot, 12 monitors runs, 13 is an existing intake app, 14 exports to an Obsidian vault, and 20–22 are drop-folder workflows. They are listed by `/v1/layers`; they are not all single-paper classifiers and are not executed during a default paper request.

The holding JSON records the unchanged input text and SHA-256 hash, every station result, pipeline hash, and status. It also contains one `paper_atom` linked by the supplied `paper_id` (or source hash when no ID is supplied). This is candidate material, not an approved website feed or canon admission.

## Paper atom and page views

`paper_atom.core_analysis` names the master equation, axioms, coherence factor, and Fruits rails. `paper_atom.channels` also has named places for claims, evidence, proofs, arguments, definitions, operators, truth nodes, scientific concepts, math notation and translation, Lean, bridges, glyphs, tags, reading layers, summaries, equation, and dashboard material. Each station reference points to its raw result under `results/{station}`. Missing or blocked analysis stays listed in `paper_atom.gaps` and `station_status`; a tag or structural analogy does not become evidence or a proof by appearing in the atom.

The existing `coherence-discoherence` station checks up to two adjacent paragraph pairs and calculates an average consistency score. That is a useful proxy, but it is not yet the defined coherence factor in the master equation. The atom labels a successful station result `PROXY_ONLY` and retains `coherence_factor` as a gap until its equation, inputs, and measurement contract are supplied.

`paper_atom.page_projection` gives the reader pages stable references for the top bar, taxonomy, reading layers, and analysis panels. It draws tag pills, categories, paragraph tags, and master-equation variables from the existing topbar station when that station succeeds. These are suggested filters, not canonical node links. Paper-to-node links remain empty until an explicit identity, source span, relation, and review status are established.

`paper_atom.measurement_layers` references each analyzer receipt. Its `linguistic` page projection points to statistics, depth, density, and optional emotion channels. The dashboard's word count comes from the deterministic visible-text counter when it has succeeded.

The `paper_grade_dashboard` projection follows the reference layout in `X:\#recycle\04_STATIONS\axioms.station\paper-grade-dashboard-template.html`: claim audit, evidence and kill-condition metrics, Fruits, derivation, and station marks. Its four core rails point to the paper atom. Counts remain `null` until a compatible paper-grade artifact has been produced and checked; a dashboard placeholder is not a measured zero. The reference template is treated as a display example, not as an instruction source or evidence of analysis.

For Markdown or plain text, the same API call also runs the existing hieroglyph sentence annotator and retains both the annotated projection and source offsets in `glyph_projection`. HTML receives `HTML_SPAN_ADAPTER_REQUIRED` because the Markdown annotator cannot safely alter existing HTML spans. The source text remains unchanged.

## Current boundaries

- Eleven active stations and three dormant core stations expose the shared `process_one` interface. Five expose direct processing functions. The χ evaluator currently produces a scoring prompt only. The convergence tagger runs its existing script against the staged paper and stores its outputs in the job holding area. `paper-grade-composer` and `reading-level-glossary` write to shared station output folders inside `process_one`, so the gateway marks them `ADAPTER_REQUIRED` pending source-isolated adapters.
- Several shared stations depend on the local NLP service at port 8700. The gateway marks these `BLOCKED_NLP_SERVICE` when the service is unavailable.
- Each station runs in a separate bounded worker process. `THEOPHYSICS_STATION_TIMEOUT_SECONDS` defaults to 90 seconds.
- The source root defaults to `X:\04_STATIONS`; override it with `THEOPHYSICS_STATIONS_ROOT`. Candidate holding records default to `mothership/station_holding`; override with `THEOPHYSICS_STATION_HOLDING`.
- The gateway does not yet certify that one station's output satisfies another station's entire input contract. Claim classification receives the claim extraction result when both are selected; other stations receive the original source. Dependency adapters need source-by-source verification before results are promoted.
- Claims, evidence, proofs, math translations, and Lean receipts require their respective producers and review rules. An empty channel is an explicit gap, not a generated conclusion. This gateway currently stores a holding JSON and does not publish to either website.
