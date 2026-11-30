# Exact supporting requirements — Claims

Source: `_final_api_calls/03_THE_CLAIM_ATOM_EXPANSION_CANON_v1_1_FOUR_OBJECT_LAYERS_FULL.md`. SHA-256 `72a0697983f44fff1840276cf7c12de4a256f9b5a5f6c9503b1ac376a1949285`. These are preserved excerpts; their presence makes no admission ruling.


---

Source lines 45–60.

## 2. THE ATOM DEFINED

**One atom = one assertion, one immutable identity, one versioned state, one independently assignable grade.**

An atom may have many sources, many evidential items, many dependencies, many countermodels, and many rendered views. It still contains only one proposition at the level being graded.

An atom is not:

- a whole paper merely renamed as a claim;
- a paragraph whose conjuncts can fail independently;
- an equation without a statement of what the equation is claimed to mean;
- a quotation treated as though quotation proves the quoted content;
- a label such as `theorem`, `physics`, or `Christian` used in place of a truth condition;
- an HTML page treated as a second source of truth;
- an automated score treated as a human admission ruling.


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

Source lines 355–403.

## 8. WHAT IT MEANS FOR A CLAIM TO OPEN

A claim opens when its compressed assertion is decomposed into the conditions that must hold for that kind of claim to be warranted. The register determines the native anatomy. Each necessary condition becomes a child atom or an explicitly typed field when it is not independently assertive.

Opening is not paraphrase. It is dependency exposure.

The general operation is:

```text
PRESERVE → SEGMENT → TYPE → EXPOSE DEPENDENCIES → GENERATE NATIVE CHILDREN
→ DEFINE TRUTH SPACE → ATTACH EVIDENCE → BUILD RIVALS → TEST → RECORD TERMINI
```

### 8.1 Preserve

Store the raw source, exact span, source hash, date, and original identifier. No later clarification may erase what the source actually said.

### 8.2 Segment

Split conjunctions, hidden conditionals, scope changes, equivocations, empirical insertions, and bridge moves. A component boundary is required whenever one part could be true while another is false.

### 8.3 Type

Assign a provisional register only after reading the claim’s actual burden. Questions belong to burdens, not disciplines. A claim found in a physics paper may be historical, mathematical, metaphysical, or theological.

### 8.4 Expose dependencies

Ask what must be defined, observed, accepted, or derived before the claim can hold. Separate formulation dependencies from truth-making dependencies and evidential dependencies.

### 8.5 Generate native children

Instantiate the register template. Each child receives its own state and grade where independent failure is possible.

### 8.6 Define the truth space

State what the world or model looks like if the claim is true, what its exact negations are, and what observations or constructions discriminate among them.

### 8.7 Attach evidence without laundering

Evidence stays in its native class. Testimony remains testimony. A proof remains conditional on its axioms. A structural match remains a bridge. A confession remains theological.

### 8.8 Build the strongest rivals

Do not compare the preferred claim with a caricature. Construct alternatives capable of producing the same observed signature.

### 8.9 Test and preserve the result

Run preregistered tests where possible. Preserve failures, countermodels, null results, and incomplete termini. The output of opening is a more inspectable object, not a guaranteed upgrade.


---

Source lines 404–430.

## 9. COMPLETION CONDITIONS FOR AN OPEN ATOM

An atom is **FULLY_OPENED** only when:

- the raw claim and source are preserved;
- independently falsifiable components are separated;
- the register-native required fields are present;
- dependencies and inference licenses are typed;
- exact negations and countermodels are present;
- evidence and proof boundaries are explicit;
- unresolved fields are marked rather than filled;
- the next discriminating test is named where closure is absent;
- all child references resolve;
- the record passes schema and integrity validation.

`FULLY_OPENED` means structurally complete for evaluation. It does not mean true, admitted, proved, or canonized.

If a required native field is absent, the atom returns:

```text
DISCOVERY_INCOMPLETE
```

with missing fields, reason, and next action.

---

