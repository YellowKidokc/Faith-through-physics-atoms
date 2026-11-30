# Exact supporting requirements — Hypotheses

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

Source lines 492–538.

## 11. PHYSICS — THE MEASUREMENT ANATOMY

```text
QUANTITY → UNITS → DYNAMICS → PROTOCOL → INSTRUMENT → DATA
→ CONTROLS → ANALYSIS/FIT → CLAIM
```

### 11.1 Quantity

Define the observable or inferred quantity operationally. If the quantity is latent, state how it connects to observations.

### 11.2 Units and scale

Record dimensions, units, scale, normalization, resolution, error model, and dimensional checks. A physical claim that should have units but cannot name them is incomplete.

### 11.3 Dynamics

State the model, governing equation, parameters, initial conditions, boundary conditions, regime of validity, and approximations. Separate a fitted equation from a derived law.

### 11.4 Protocol

Describe sampling, intervention, randomization, calibration, exclusion criteria, preregistration, and stopping rules. Retrospective choices are marked.

### 11.5 Instrument

Record device, calibration state, sensitivity, specificity, noise floor, drift, saturation, preprocessing, and observer/software involvement.

### 11.6 Data

Preserve raw data or a hash-addressed location, transformations, missingness, exclusions, and data lineage. A chart is a projection, not the raw evidence.

### 11.7 Controls

Include negative controls, positive controls, sham conditions, baselines, rival models, leakage checks, and confound tests appropriate to the domain.

### 11.8 Analysis and fit

Record estimator, uncertainty, model comparison, sensitivity analyses, multiple-testing treatment, assumptions, and out-of-sample behavior. Good fit is not automatically identification of the true mechanism.

### 11.9 Physical claim

State the narrow empirical consequence supported by the measurement chain. Metaphysical or theological interpretation, if present, opens separately as a bridge or theological atom.

### 11.10 Physics completion rule

A physics claim missing operational quantity, units where applicable, protocol, instrument/data provenance, uncertainty, and controls returns `DISCOVERY_INCOMPLETE`.


---

Source lines 681–688.

## 15. OTHER REGISTERS

The five templates above are mandatory cores, not a ban on other registers. Information, consciousness, moral, normative, computational, linguistic, and first-person claims require their own ratified templates. Until ratified, they use the universal envelope plus the closest applicable domain extension, with unresolved burdens marked `OPEN`.

No discipline becomes the master classifier. The burden of the assertion selects the extension.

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

