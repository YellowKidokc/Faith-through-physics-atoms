# Exact supporting requirements — Falsification and countermodels

Source: `_final_api_calls/03_THE_CLAIM_ATOM_EXPANSION_CANON_v1_1_FOUR_OBJECT_LAYERS_FULL.md`. SHA-256 `72a0697983f44fff1840276cf7c12de4a256f9b5a5f6c9503b1ac376a1949285`. These are preserved excerpts; their presence makes no admission ruling.


---

Source lines 204–352.

## 7. THE MINIMAL UNIFIED ATOM RECORD

A full record should be capable of expressing the following envelope. Concrete field names may be adapted only through a versioned schema and migration map.

```yaml
identity:
  id:
  object_type: CLAIM | EVIDENCE | PROOF | PROCESS
  parent_id:
  atom_family:
  layer:
  component:
  version:
  content_hash:

provenance:
  raw_statement:
  source_uri:
  source_span:
  source_hash:
  author_or_witness:
  date_received:
  ai_contribution_declared:

claim:
  statement_technical:
  statement_plain:
  exact_negations: []
  scope:
  quantifiers: []
  boundary_conditions: []
  identity_conditions: []

axes:
  lifecycle_state:
  proof_class:
  register:
  ic_grade:
  why_outcome:

discovery:
  referent:
  distinctions: []
  identity_conditions: []
  dependency_floor: []
  operations: []
  constraints: []
  invariants: []
  collapse_conditions: []
  consequences: []
  representation_ladder: []
  formalization_boundary:

truth_space:
  if_true: []
  if_false: []
  false_worlds: []
  countermodels: []

reverse_reconstruction:
  candidate_grounds: []
  inference_steps: []
  unique_recovery: false

evidence:
  support: []
  challenge: []
  negative_controls: []
  independent_inputs: []
  limitations: []

proof:
  specification:
  formal_statement:
  axioms_used: []
  definitions_used: []
  lemmas_used: []
  receipt:
  what_checked: []
  what_not_proved: []

convergence:
  compared_atom_ids: []
  anonymized_signatures: []
  candidate_mapping: []
  rivals: []
  verdict:

why_closure:
  ladder_levels: []
  explanation_types: []
  non_restatement_pass:
  outcome:
  closure_level:
  next_discriminating_test:

classification:
  emergent_labels: []
  inherited_labels: []
  reconciliation_status:

root_pass:
  root_id:
  grounding_verdict:
  added_premises: []

gauntlet:
  countermodels: []
  kill_conditions: []
  preregistration_receipt:
  execution_receipts: []

admission:
  graph: candidate | admitted
  human_ruling: pending
  ruling_actor:
  ruling_date:
  rationale:

dependencies:
  depends_on: []
  supports: []
  challenges: []
  expands: []
  bridges_to: []
  supersedes: []

corrections: []
projections: []
```

The universal envelope is composed with exactly one type extension:

```yaml
claim_extension:     { register_anatomy, truth_conditions, exact_negations }
evidence_extension:  { source, custody, protocol, conditions, raw_record,
                       derived_artifacts, controls, independence_map,
                       discrimination_statement }
proof_extension:     { premises, inference_rules, derivation_steps, conclusion,
                       assumption_register, receipt, interpretation_boundary }
process_extension:   { purpose, inputs, preconditions, steps, decision_points,
                       outputs, discriminating_power, failure_modes, version,
                       run_receipt }
```

An absent value is not permission to guess. Use a declared null, `UNKNOWN`, `NOT_APPLICABLE`, or `OPEN` according to the schema.

---


---

Source lines 1095–1114.

## 20. THE PRESSURE TEST

Every preferred mapping faces four attacks.

### 20.1 Remove the labels

If the match disappears when evocative names are removed, the candidate was lexical rather than structural.

### 20.2 Permute the pairings

Generate alternative pairings subject to the same rules. The preferred mapping must demonstrate an advantage not created by hand-selection.

### 20.3 Construct the strongest rival

The rival should explain the same signature with equal care. A naturalistic, alternative theological, mathematical, historical, or artifact-based account is not weakened to make the preferred bridge look unique.

### 20.4 Measure advantage

Use preregistered criteria: preserved relations, dependency alignment, operational commutativity, collapse prediction, translation stability, complexity penalty, and holdout behavior. A score is evidence about a test, not a probability that the metaphysical conclusion is true.


---

Source lines 1265–1276.

## 28. FAILURE PROPAGATION

Failure propagates only along load-bearing dependencies.

- If B deductively depends on A and A is falsified, B becomes upstream-falsified unless an independent derivation is recorded.
- If B is merely motivated by A, falsifying A removes that motivation but may not falsify B.
- If two claims are joined by analogy, falsification does not automatically cross the bridge.
- Bridge propagation is permitted only under the active schema’s approved grades and relation rules.
- An interpretation does not inherit theorem status, and a theorem does not inherit empirical truth from an interpretation.

The graph must make the blast radius inspectable before a ruling is applied.


---

Source lines 1277–1343.

## 29. THE CORRECTION RECORD — THE CORPUS IMMUNE SYSTEM

A correction is a first-class governance record, not an in-place edit and not a fifth epistemic object layer. It opens as:

```text
ORIGINAL → DEFECT CLASS → DEFECT STATEMENT → EVIDENCE → PROPOSED TEXT OR ACTION
→ DOWNSTREAM INVALIDATION MAP → HUMAN RULING → RESTORATION PATH → RECEIPT
```

### 29.1 Original

The correction points to the exact object or edge version and preserves its bytes, content hash, projections, prior state, and context. The target remains resolvable after correction.

### 29.2 Defect class

```text
LOCAL_DEFINITE_FIX    — spelling, broken reference, formatting, or other bounded repair
SUBSTANTIVE_CORRECTION — meaning, evidence, derivation, scope, or warrant materially changes
WITHDRAWAL             — the author or ruler removes the object from current use
RECLASSIFICATION       — primary content remains, but type, register, grade, or state was wrong
```

The class determines required review and blast-radius handling. A substantive change may never be disguised as a local fix.

### 29.3 Defect statement

State exactly what is wrong, where it occurs, how it was detected, and what remains valid. Avoid global language when the defect is local.

### 29.4 Evidence

Link the evidence atoms, proof receipts, countermodels, process failures, or governance rulings that warrant correction. The correction’s existence does not prove its diagnosis.

### 29.5 Proposed text or action

Provide the replacement object, weakened scope, new grade, withdrawal notice, or reclassification as a staged proposal with hashes and a readable diff. The proposal does not overwrite the target before ruling.

### 29.6 Downstream invalidation map

Traverse typed dependencies and classify each downstream effect:

```text
UNAFFECTED
REVIEW_REQUIRED
WEAKENED
UPSTREAM_FALSIFIED
PROJECTION_REBUILD_REQUIRED
RERUN_OWED
```

Bridge, analogy, interpretation, and motivational edges are evaluated by their actual propagation rules; the system does not invalidate by mere adjacency.

### 29.7 Human ruling

The ruler accepts, rejects, modifies, or defers the correction. The record names actor, authority, date, rationale, dissent or unresolved issue, and effective graph state. Automation may prepare the packet but cannot issue the ruling.

### 29.8 Restoration path

The correction records how to reconstruct the pre-correction state, including object hashes, schema and process versions, projection locations, and ledger events. Restoration does not erase the correction; it creates another ruled state transition.

### 29.9 Receipt and re-entry

The receipt records applied changes, hashes, affected edges, regenerated projections, validation results, and unresolved reruns. Every corrected atom re-enters the Unified Grammar pipeline at Stage 0 with its provenance intact.

Corrections print wherever the corrected claim printed. Nothing is silently edited or deleted. Falsified and withdrawn atoms remain visible with their lessons. Supersession changes current preference, not historical existence. The correction ledger is the corpus’s memory of its mistakes—and therefore part of its credibility.

---

