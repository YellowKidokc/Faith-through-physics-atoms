# Definitive contract and API architecture

## 1. What the system produces

For one exact version of one paper, the system produces one record containing:

1. immutable identity and source hashes;
2. segmented claims and hypotheses;
3. definitions, assumptions, dependencies, and inference steps;
4. evidence for and against each claim, with source bearing and independence;
5. proof objects and proof burdens, separated by proof kind;
6. falsifiers, boundary conditions, rivals, negative controls, and ablations;
7. proposed Lean 4, Z3, and Python jobs;
8. runner-owned receipts from any jobs actually executed;
9. a complete category applicability matrix;
10. a beacon describing what the record has, needs, and would break under;
11. proposed inter-record matches and human rulings kept as separate layers;
12. Markdown and HTML projections of the same versioned record.

The record is the authority for projections. HTML cards and Markdown blocks are views, not rival copies of truth.

## 2. The seven core families

| Family | Question | Required separation |
|---|---|---|
| Claim | What exactly is asserted, by whom, with what scope and modality? | Source assertion versus reviewer reconstruction |
| Proof | How is the conclusion said to follow? | Deduction, derivation, calculation, model result, argument, and rhetoric |
| Evidence | What observed or sourced material bears on the claim? | Artifact existence, source fidelity, evidential bearing, and truth |
| Lean 4 | What conditional theorem can be kernel-checked? | Theorem validity versus premise truth and source alignment |
| Z3 | Are encoded constraints satisfiable, inconsistent, or counterexample-bearing? | Solver result versus adequacy of the encoding |
| Hypothesis | What discriminating expectation follows if the claim is right? | Prediction versus post-hoc accommodation |
| Falsification | What would defeat, narrow, or reclassify the claim? | Predeclared failure condition versus retrospective rescue |

Definitions, ORBITS, links, isomorphisms, rivals, Python checks, and final review remain supporting stations because the seven families cannot be evaluated honestly without them.

## 3. Exhaustiveness without fabrication

The category registry is intentionally larger than the project's usual operating region. Every API response includes an `applicability_matrix` containing every registry category ID.

Allowed states:

- `applicable`: the category bears on the source; linked records are required.
- `not_applicable`: it genuinely does not bear; a reason is required.
- `unknown`: applicability cannot yet be determined; missing information is required.
- `not_assessed`: the run did not inspect it; the omission remains visible.

This is the answer to the thousand-category problem. The system pays the small cost of asking about every category, but it does not pay the epistemic cost of inventing a thousand answers.

Coverage is measured with denominators:

```text
registry_total = every category in the pinned registry
accounted_for = rows with a legal state
applicable_total = rows marked applicable
substantive_complete = applicable rows linked to sufficient records
```

No run may call itself complete unless `accounted_for == registry_total`. It may still be substantively incomplete, and that incompleteness must remain visible.

## 4. One logical API call, three authority layers

### Layer A: runner-owned request

The runner supplies exact source text, byte and text hashes, source spans, registry version/hash, schema version/hash, prompt version/hash, existing record identities, bounded context, provider settings, and budgets.

### Layer B: model-owned draft

One call may return claim segmentation, category applicability, proof reconstruction, evidence assessment limited to supplied artifacts, hypotheses, falsifiers, rivals, and proposed formal jobs. It may not claim an execution occurred or award a verified status.

### Layer C: executor and human attachments

Lean, Z3, Python, retrieval, experiment, and citation-verification systems attach signed/hash-bound receipts later. A final review is recomputed from the draft plus receipts. Human rulings are appended, never inferred from model output.

One coherent API request therefore means one dossier-drafting call, not one model pretending to be the model, theorem prover, SMT solver, laboratory, librarian, and human judge simultaneously.

## 5. Beacon matching

Each record publishes stable arrays:

- `have`: typed contributions, evidence, definitions, theorem shapes, data, or controls;
- `need`: missing definitions, premises, evidence, proofs, rivals, or executions;
- `break_if`: kill conditions and dependency failures;
- `category_ids`: applicable registry IDs;
- `dependency_ids`: exact upstream records;
- `bridge_candidates`: proposed mappings with preserved and lost structure.

A matcher may propose a relationship when one record's `have` overlaps another's `need`, when their typed structures agree, or when one record's `break_if` targets another's premise. Matches remain proposals. Only accepted structural identity or isomorphism links may propagate falsification, and even those require a recorded ruling.

## 6. Formal rigor floor

Every substantive formal job must carry:

1. frozen source claim and strongest fair formal statement;
2. definitions and added premises;
3. source-to-formal alignment map;
4. non-vacuity/satisfiability control;
5. definitional-triviality/false-positive control;
6. strongest rival or countermodel;
7. ablation and role-permutation control;
8. positive target after the controls;
9. exact versions, commands, hashes, exit codes, logs, and target coverage;
10. bounded result language stating what the run did not establish.

Lean receipts additionally require theorem names, `#print axioms`, and explicit `sorry`/`sorryAx` checks. Z3 receipts require expected and actual SAT/UNSAT results plus satisfiable controls; `unknown` cannot pass. Python receipts require result artifact hashes and controls with expected outcomes.

## 7. Claim and proof compatibility signals

Claims and proofs share typed dimensions so that a proof can announce what it can discharge and a claim can announce what it requires. Important dimensions include quantifier, modality, inference class, domain, object type, temporal scope, causal direction, statistical burden, empirical observability, formal decidability, bridge grade, and falsification mode.

A proof is compatible only if it meets the claim's burden. For example:

- a Lean proof can discharge a deductive consequence under formal premises;
- it cannot establish that those premises describe nature;
- a dataset can support an empirical association;
- it cannot by itself establish metaphysical identity;
- a structural analogy can illuminate;
- it cannot propagate falsification as though it were an isomorphism.

## 8. Article embedding

Markdown embeds a fenced `cpe-lfh-record` JSON block or links a sidecar by hash. HTML embeds the same JSON in:

```html
<script type="application/json" class="cpe-lfh-record" data-schema="cpe-lfh-unified/1.0">...</script>
```

Public cards render bounded summaries. Review views expose the full record. Private source packets, credentials, and internal deliberation are never copied into public HTML automatically.

## 9. Version and change rules

- Source changes create a new source hash and invalidate stale receipts.
- Schema, registry, or prompt changes are pinned per run.
- Claim identity survives wording revisions; materially different propositions get new versions or IDs.
- Failed and superseded claims remain addressable.
- A category may be added without breaking older records, but an older record is incomplete against the newer registry until re-assessed.
- Generated projections must state the record hash from which they were rendered.

## 10. What is complete here

This package supplies the governing architecture, registry build, schema, unfilled template, combined-call prompt, dry-run request builder, validator tests, and three source-bound Markdown/HTML demonstrations. It does not contain paid model results or real Lean/Z3/Python executions for those demonstrations.

