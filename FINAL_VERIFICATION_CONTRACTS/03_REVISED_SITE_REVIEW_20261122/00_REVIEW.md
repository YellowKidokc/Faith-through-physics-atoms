# Revised CHAPEL package — thorough review

Codex · November 22, 2026. Scope: the updated Desktop zip, its seventeen extracted pages, their changes from the earlier copy, local browser behavior, and the displayed YAML against the current shared contract.

**Verdict: keep this design and proceed with the God as Root data pilot.** The six requested corrections are substantially present. No replacement site or folder redesign is needed. The items below are bounded integration/interaction fixes before freezing the reusable shell.

## What was verified

- The zip was extracted into a fresh `CHAPEL — Ten Questions, One Record — REVIEW 20261122` Desktop folder; the earlier extraction remains intact.
- All seventeen pages were inspected, including the new God as Root shell. Changes to the earlier sixteen pages were compared as text, with exact source hashes retained.
- All local page targets and static anchor references resolve; no duplicate static IDs were found.
- All six correction groups appear: multiple feeders; untruncated source assertions/current Claims home; definition/criterion timing and root boundaries; tool-execution ownership and incomplete-proof handling; proposed identities/aliases; evidence bearing and scoped dependency effects.
- Offline browser checks: **62 passed**, including page rendering, visible record toggles, zoom/Escape, all ten God as Root pills, cold-load section links and mobile layout checks where they fit. No JavaScript page errors were recorded. Findings are preserved rather than counted as passes.
- **24 displayed station stubs** conform to their station schema. These are compatible empty shapes, not completed assessments.
- God as Root explicitly says `UNDER_FINAL_REVIEW`, `private_review`, empty ORBITS and unassessed sections. It records the aliases without equating them and identifies the page as a shell rather than a second manuscript.

## Bounded fixes for the page owner

### 1. Claims samples are display shorthand, not valid YAML

The three Claims examples in `index.html`, `cls.html`, and `godroot.html` contain lines such as `quantifier · modality · scope · time_context` followed by mapping keys. The complete blocks cannot be parsed as YAML. This is not a failure of the 24 normal station stubs.

Either label these examples **illustrative shorthand — not an import record**, or generate them from `01_CLAIMS/05_MASTER_CLAIM_TEMPLATE.yaml` using a YAML serializer. Actual data ingestion must use the validated claim bundle, not scrape the visual example. A claim card and its containing `claim_bundle` are distinct schema levels.

### 2. God as Root handles the section hash only on initial load

All ten pills work and a cold load of `godroot.html#panel-05` opens the intended section. Changing to that hash while the page is already open does not activate the target panel. This affects same-document navigation/history.

Use one activation function for both initial load and `hashchange`, resolving the ID with `getElementById`. Keep pill state and panel state synchronized. Retest the ten pills, reload and Back/Forward; no content restructuring is needed.

### 3. Expanded copies duplicate element IDs

The zoom handler clones source IDs into the overlay. Reproductions include `rule-two`, `y-01-CLS` and `body-placeholder`. The original static pages have unique IDs; the duplication is introduced by interaction. The close handler hides rather than clears the overlay, so cloned nodes should also be removed on close.

Give cloned IDs a modal-only prefix and update their local references, or remove IDs from a display-only clone; preserve source IDs. Clear the overlay when closed. Do not remove IDs from the original page merely to satisfy the modal.

### 4. The naming page overflows at 500px

`paper.html` measured a 587px document width in a 500px viewport. The other tested pages fit that viewport. Constrain/wrap the naming table and long code strings, or use a locally scrollable table container without widening the whole page.

## One explanatory consistency edit

The station prose correctly puts definitions before formalization and failure criteria before tests, while the overview chain still shows A before FAL and DEF. Label that chain as a conceptual grouping, or redraw the dependency order to agree with the prose. The public reading order remains the ten questions; execution order is a separate concern.

## Contract compatibility

Route and profile can coexist: route records the support being claimed; profile records the burden of the assertion. No winner is required. Until a revised field is explicitly adopted, retain a proposed kernel route under the claim's existing `extensions` rather than adding a forbidden extra top-level field. Keep source-declared and reviewer-proposed routes distinct.

The HTML contains interactive placeholders and examples; it does not yet load a live `GOD_IS_RECORD.yaml`. Filling those placeholders still requires the source-pinned record and the owner’s integration. The shared Python renderer can produce a projection, but it does not supply missing research or actual execution receipts.

The new source snapshot does not include the generator or `_patch_20261122_codex_handoff.py`. Therefore the reported generator hash and hosted publication/synchronization were not independently verified here. The reviewed zip's full SHA-256 is recorded in `SOURCE_AND_STATIC_CHECKS.json`; it must not be confused with a generator hash.

## Evidence and limits

- `SOURCE_AND_STATIC_CHECKS.json`: source hashes, extraction paths, links, resources, prior-copy comparison.
- `DIFFS/`: changes against the earlier pages.
- `DISPLAY_YAML_CHECKS.json`: 24 compatible stubs and three unparseable shorthand examples.
- `BROWSER_CHECKS.json`: passed interactions and recorded findings.
- `INDEX_DESKTOP.png`, `GODROOT_DESKTOP.png`, `GODROOT_MOBILE.png`: inspected screenshots.

The site remains with one editor. No source HTML, generator, manuscript, identities, folders, standings or shared engine was changed. No paid/model calls, Lean/Z3 checks or scientific Python tests were run. Local browser behavior and record-shape checks do not verify the underlying research.
