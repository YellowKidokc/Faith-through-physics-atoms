# Universal Atom API Contract v1.0

> Expansive YAML/JSON contract for atoms in the Consilience Atlas.  
> Every block is optional; each atom type only fills the blocks it needs.  
> The atom shell (`_template/html/atom-shell.html`) renders any valid payload.

---

## Design rule

**One schema, many atom types.** The contract carries every classification the corpus might ever need, but an API call or pipeline step only populates the fields relevant to the atom it is building.

- `atom.type` picks the lens labels in the Periodic-15 strip.
- `atom.status` drives computed `Standing` and `Grade`.
- Empty or missing fields render as **TODO** in the shell.

---

## Top-level structure

```yaml
schema_version: "atom-universal/1.0"

atom:
  id: readable ID, e.g. "ATOM.ME.L5.C1"
  uuid: permanent UUID
  type: claim | evidence | proof | lean | bridge | definition | registry | paper_component
  status: leanProven | structurallyMapped | leanDefined | empiricallyTestable | theologicallyIdentified | open | teachingLayer
  role: human-readable role
  title: short title
  claim: one-sentence proposition
  commitment: Canon | Working | Deprecated
  register: canon | declaration

  # Type-specific blocks: fill only the block matching atom.type
  claim_block:       { ... }
  evidence_block:    { ... }
  proof_block:       { ... }
  lean_block:        { ... }
  bridge_block:      { ... }
  definition_block:  { ... }

  # Cross-cutting analysis blocks (may be omitted if not needed)
  truth_status:      { ... }
  inference:         { ... }
  evidence_contract: { ... }

# Addressing and identity (top-level, siblings of atom)
identity:          { ... }
nabla:             { ... }
epistemic:         { ... }
markers:           { home, native[], bridged[] }

# Periodic-15 lens values (slots 05–08)
lens: { m05, m06, m07, m08 }

# Graph / provenance
source:            { document_id, spans[] }
dependency_spine:  { upstream[], center, downstream[] }
evidence_graph:    { nodes[] }

# Lifecycle / audit
kill_conditions:   []
predictions:       []
contradictions:    []
prior_art:         []
receipts:          { human, python, api, method_convergence }
alerts:            [{ level, text }]

computed:
  standing: string
  grade: string
  dispute: string
  runs: number
  degree: string
  blast_radius: number
  articulation_point: boolean
  dependency_depth: number
  reachability_up: number
  reachability_down: number
```

---

## Type-specific blocks

### `claim_block`

Used when `atom.type == "claim"`.

```yaml
claim_block:
  proposition_plain: plain-language version of the claim
  quantifier: all | some | one | usually | probably
  modality: actual | possible | necessary | impossible | obligatory | permitted | forbidden
  claim_species:
    - mathematical
    - theorem
    # also: definitional, logical, singular_factual, empirical_generalization,
    # statistical_probabilistic, causal, historical, existential, universal,
    # modal, interpretive, normative_value, policy_prescriptive,
    # metaphysical_ontological, theological, bridge_correspondence
  claim_level: formal | bridge | philosophical | physics | meta | editorial | theological
  defense_class: ROOT | AXIOM | CLOSURE | DERIVATION | ADMISSION | RHETORIC | UNCLASSIFIED
  framework_lane: physics | master_equation | ten_laws | trinity | axioms | consciousness | morality | crown | story | meta | other
  physics_claim_type:
    established_physics | physics_model | mathematical_formalism | simulation_runtime |
    empirical_prediction | bridge_mapping | theological_interpretation | story_rendering | not_physics
  falsification_condition: what would kill it
  verification_status: short status
  dependencies: [id, id, ...]
  negative_guards: [string, ...]
```

### `evidence_block`

Used when `atom.type == "evidence"`.

```yaml
evidence_block:
  source_type: academic | LLM | wiki | dataset | competing_framework
  source_ref: citation / URL / dataset ID
  coverage_relation:
    establishes | supports | partially_supports | consistent_with | contextualizes |
    qualifies | contradicts | partially_contradicts | is_silent
  covered_components: [component, ...]
  supporting_evidence: [string, ...]
  contrary_evidence: [string, ...]
  key_sources: [string, ...]
  citation_status: verified | unverified | retracted
  independence_group: string
  replicates: boolean
```

### `proof_block`

Used when `atom.type == "proof"`.

```yaml
proof_block:
  method: e.g. "Z3 SMT-LIB", "hand", "Lean 4"
  target_claim_id: the claim this proof targets
  assumptions: [string, ...]
  receipt: short receipt, e.g. "Z3 2026-10-11 · 18/18"
  solver: tool name
  result: result summary
```

### `lean_block`

Used when `atom.type == "lean"`.

```yaml
lean_block:
  theorem_name: e.g. "listProd_eq_zero_iff"
  file_path: e.g. "ProductionKernel.lean"
  line_range: e.g. "42-58"
  commit_hash: git commit
  zero_sorry: boolean
  compile_status: success | failure | pending
  axioms_used: [string, ...]
  build_receipt: e.g. "CI 2026-10-08 · lake build green"
```

### `bridge_block`

Used when `atom.type == "bridge"`.

```yaml
bridge_block:
  source_domain: PHY
  target_domain: THE
  bridge_grade: structural_identity | structural_isomorphism | structural_analogy | metaphorical
  mapping_proof: string
  bidirectional_test: string
  propagates_falsification: boolean
```

### `definition_block`

Used when `atom.type == "definition"`.

```yaml
definition_block:
  term: defined term
  distinguishes_from: what it is not
  used_by: [atom id, ...]
  invariants: [string, ...]
```

---

## Cross-cutting blocks

### `truth_status`

```yaml
truth_status:
  ontic: true | false | unknown
  epistemic:
    unsupported | some_support | supported | strongly_supported |
    demonstrated_or_established | evidence_against | refuted | formally_derived |
    experimentally_established | measurement_reported | observationally_supported |
    model_dependent | contested | insufficient | no_evidence
```

### `inference`

```yaml
inference:
  inference_type:
    deductive | inductive | abductive | analogical | statistical | causal |
    transcendental | interpretive | theological
  strength: demonstrative | very_strong | strong | moderate | weak | speculative
  description: string
  known_gaps: string
```

### `evidence_contract`

```yaml
evidence_contract:
  contract: what would satisfy the claim
  observations: what was found
  support_assessment: how well observations fulfill the contract
```

---

## Identity / addressing blocks

### `identity`

```yaml
identity:
  semantic_code: "ATOM.ME.L5.C1"
  human_label: "Closed-System Trilemma"
  publication_state: canon | draft | review
  version: "1.2"
  source_hash: "sha256:..."
  last_computed: "2026-10-15T20:31:00Z"
```

### `nabla`

```yaml
nabla:
  address: "TECH/MASTER_EQUATION/F/AI_RESEARCH/T/R1"
  vector:
    G: 3
    M: 3
    E: 0
    S: 0
    T: 3
    K: 3
    R: 3
    Q: 0
    F: 3
    C: 3
  hash: "[C·Q][G·S][K·E][M·F][T·R]"
  confidence: 0.91
```

### `epistemic`

```yaml
epistemic:
  class: theorem | definition | observation | interpretation | hypothesis
  class_label: human label
  scope_class:
    level: G1 | G2 | G3 | G4
    label: string
    basis: string
  derivation_status: string
  external_independence: high | medium | low
```

### `markers`

```yaml
markers:
  home: MAT
  native: [MAT, PHY, INF]
  bridged: [THE]
```

---

## Graph / provenance blocks

### `source`

```yaml
source:
  document_id: master-equation-v5
  spans:
    - span_id: SPAN-001
      text: "The closed-system trilemma..."
      lines: "142-158"
```

### `dependency_spine`

```yaml
dependency_spine:
  upstream:
    - { id: atom-existence, symbol: "∃", name: Existence, grade: B, type: claim, hiero: "ℂ" }
  center: { id: atom-me, symbol: "∫χ", name: "Master Equation", grade: B, type: equation, hiero: "Σ" }
  downstream:
    - { id: atom-negentropy, symbol: G, name: Negentropy, grade: B, type: variable, hiero: "χ" }
```

### `evidence_graph`

```yaml
evidence_graph:
  nodes:
    - { id: AX-ME-01, role: claim, title: "The Master Equation" }
    - { id: listProd_eq_zero_iff, role: lean, title: "Product collapse theorem", edge: formalizes }
    - { id: CI-2026-10-08, role: receipt, title: "lake build · CI green", edge: verifies }
```

---

## Examples

See the `examples/` folder:

- `claim.yaml` / `claim.json`
- `evidence.yaml` / `evidence.json`
- `proof.yaml` / `proof.json`
- `lean.yaml` / `lean.json`

---

## Using with the atom shell

### Generated per-atom page

```python
import json

shell = open('atom-shell.html').read()
atom = json.load(open('examples/claim.json'))

block = f'<script type="application/json" id="atom-data">\n{json.dumps(atom)}\n</script>'
page = shell.replace('<script type="application/json" id="atom-data"></script>', block)
open('claim-AX-ME-01.html', 'w').write(page)
```

### Universal viewer

```bash
cd _template/html
python -m http.server 8000
```

Browse to `http://localhost:8000/atom-shell.html?atom=../schemas/examples/claim.json`.

---

## Version history

- `v1.0` — 2026-10-15 — unified contract from CLAIM_ATOM_NODE_TYPES, Claim Evidence Lane Framework, Truth Capsule, Evidence Contract, meta_claim_extractor, and atom shell v1.2.
