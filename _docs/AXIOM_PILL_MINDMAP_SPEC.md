# Axiom Pill Mind Map Spec

Purpose: render individual axiom atoms as a readable map without flattening the
entire axiom spine into one chain.

Each axiom pill is one inspectable node. The map shows local dependencies,
claim type, evidence burden, risk, Lean role, and kill condition.

## Axiom Pill Slots

| Slot | Source Field |
|---|---|
| Axiom ID | `axiomRegistry.axiomID` |
| Old ID | `axiomRegistry.oldID` |
| Title | `name` |
| Claim class | `claimClass` |
| Plain statement | `statementPlain` |
| Technical statement | `statementTechnical` |
| Mathematical form | `mathematicalForm` |
| Logical force | `axiomRegistry.logicalForce` |
| Lean role | `axiomRegistry.leanKind` + `axiomRegistry.kernelRole` |
| Risk | `axiomRegistry.riskLevel` |
| Module | `axiomRegistry.moduleID` + `axiomRegistry.moduleTitle` |
| Dependencies | `edges[type=dependsOn]` |
| Kill condition | `falsificationCondition` |
| Propagation test | `axiomRegistry.propagationTest` |
| Eliminated worldview | `axiomRegistry.worldviewsEliminated` |

## Axiom Claim Types

| Type | Meaning | Evidence Burden |
|---|---|---|
| `floor_axiom` | Declared floor commitment | State premise and boundary |
| `definition` | Term-setting node | Check consistency and no drift |
| `theorem` | Derived node | Show derivation or formal receipt |
| `mathematical` | Formal/math structure | Derivation, type check, or proof |
| `empirical_anchor` | Claim touches observable data | Dataset/method/source |
| `prediction` | Future or testable expectation | Date, metric, falsifier |
| `bridge` | Cross-domain mapping | Bridge grade and boundary |
| `boundary` | Limit or guardrail | Explain what it blocks |

## Mind Map Rule

The map should not say "188 axioms are all equally foundational."

It should say:

1. Here is an individual axiom atom.
2. Here is what kind of thing it is.
3. Here is what it depends on.
4. Here is what depends on it.
5. Here is what would break it.
6. Here is whether it is Lean-ready, risky, provisional, or floor-level.

## Visual Grouping

Use module clusters first:

- `M01` Information Ground
- `M02` Coherence / Master Equation
- `M03+` as present in registry

Then color by claim class:

- floor axiom: dark indigo
- definition: teal
- theorem: amber
- mathematical: blue
- empirical/prediction: green
- bridge/boundary: rose

Risk should be visible as a small badge, not as a hidden field.

---

## Layered Resolutions — David's ruling, 2026-11-27 (DRAFT for review, kimi-code)

David's direction, his words: several layers. The outward layer is the questions
and the questions they answer. Zooming in: domains, tag words, mathematical
components, ISOs, and everything else.

### Resolution stack (zoomed out → zoomed in)

| Layer | Node | Data source | Coverage audit (191 atoms, 2026-11-27) |
|---|---|---|---|
| L0 Questions | One node per Question Q0–Q12; atoms cluster under the question they answer | `keywords` Q-tags | All 13 Q-tags present in corpus. Q6×38, Q10×36, Q3×24, Q5×21, Q8×14, Q12×12, Q9×9, Q11×9, Q2×5, Q4×4, Q0×2, Q1×2, Q7×4. **GAP: canonical question texts not found in this repo — must come from David/vault before L0 ships.** |
| L1 Domains | 9 registry domains | `axiomRegistry.domain` | Ontological 59, Divine 29, Relational 21, Material 21, Human 14, Laws 13, Primordial 10, Eschatology 9, Falsification 4. Clean. (Plus a long tail of free-text domain strings that should be mapped into the 9 or dropped.) |
| L2 Modules | M01–M25 | `axiomRegistry.moduleID` | Complete; this is the current page's grouping. |
| L3 Tag words | Keyword constellation | `keywords` | 245 distinct tags across all 191 atoms. **GAP: noisy vocabulary — mixes Q-tags, section anchors (A1.3), domain names, and free words. Needs a controlled tag list before this layer is honest.** |
| L4 Math components | Shared math objects (variables/operators/forms) linking atoms | `mathematicalForm` | 189/191 atoms carry a math form. **GAP: math forms are free text, not normalized symbols; needs parsing into a symbol registry to draw real shared-component edges.** |
| L5 ISOs / bridges | Isomorphism edges between domains | — | **GAP: no isomorphism edge type exists. All 335 edges are dependsOn; only 3 atoms are claim-class `bridge`. This layer is a schema extension, not a render job.** |

### Standing rules at every resolution

- Claim class stays the color system; risk stays a visible badge (original spec).
- Kill condition is one click away on any atom, at any zoom.
- The map never flattens into one chain. Layers are lenses, not a hierarchy of importance.
- Second axis available as a filter, not a layer: `questionType` — Type 1 (Does X hold?) ×55, Type 2 (What IS X?) ×74, Type 3 (What grounds X?) ×16, Type 4 (What must X be?) ×35, unset ×11.
- Known islands: 13 atoms have no dependsOn edges; they must still appear, flagged as unconnected.

### Build order (proposal)

1. L0 Questions + L1 Domains + L2 Modules render from existing data today.
2. L3 after tag vocabulary is controlled.
3. L4 after math-form normalization.
4. L5 after isomorphism edges are authored (crew work, not frontend work).

---

## Existing Visual Foundation — verified 2026-11-27 (kimi-code)

Do not design the HTML from nothing. Three files already exist; David ruled
they are the visual foundation. Locations:

| File | Role | Location |
|---|---|---|
| `atom_ledger_prototype.html` | Original atom/claim ledger. RETIRE as historical reference only. | `D:\GitHub\pipeline-workflows\API\02_C_P_E_L\` (copies in 057_API_DEEP templates) |
| `atom_ledger_snapshot_preview.html` | Compact expandable claim component + six ORBITS fields | `\192.168.2.50\h_hp\Desktop\KIMI_HTML_KIT\05_ATLAS_VIEWERS\` |
| `theophysics_atlas_unified_resolution_stack.html` | Deep-dive architecture: paper view, addressable claims, derivation chains, dependency spine, bridges, receipts, audit, kill conditions, Supported/Overstated/Wrong review, axiom graph, series nav | same folder (+ `Desktop\Documents\`) |

### Verification notes (checked against the actual files)

- Six ORBITS fields confirmed in snapshot: O·Operator, R·Readout, B·Boundary, I·Invariant, T·Transition, S·State (`orbit-strip`, line 203/605).
- Unified stack confirmed: series navigation, bridge records, derivation chains, receipts, kill conditions, Supported/Overstated/Wrong review labels all present.
- Correction to the review: the unified stack ALREADY has a Warrant tab (`tab-warrant`, line 1337). The scaffold for inference warrants exists; what is missing is the data contract requiring a written warrant per supports-edge, not the UI.
- Historical-data warning confirmed: prototype is heavy with `Canonical` / `FLOOR` / `VERIFIED` / `machine-checked` sample labels; unified stack is nearly clean (2 `Verified`, 2 `draft`). All embedded data must be regenerated from current receipts — design reusable, data not.

### Data contract — seven additions (from review, David-approved direction)

1. **Hypotheses/predictions**: prediction, expected result, test, result, interpretation. (Absent from all three files.)
2. **Assumption register**: which premises are load-bearing, first-class.
3. **Inference warrant**: required written warrant per supports-edge (UI tab exists; make it mandatory data).
4. **Rival explanations**: strongest rival, evidence favoring it, discriminating test, unresolved result — first-class objects.
5. **Falsification record**: tested?, exact inputs, controls, countermodel, result, receipt, effect on claim.
6. **Independent statuses**: replace collapsed FLOOR/VERIFIED/DRAFT/PROSE with separate axes — execution / evidential support / formal proof / canon / publication.
7. **Scope and defeaters**: where it holds, where it does not, rebutting / warrant / assumption defeaters.

### Combined design (agreed)

```text
Readable paper
    ↓ click a marked sentence
Snapshot claim card (atom_ledger_snapshot_preview)
    ↓ expand
Atom evidence graph
    ↓ deep dive
Unified Resolution Stack (claim · foundations · derivation · proof ·
    evidence+warrant · Lean · hypothesis/test · falsification · rivals ·
    ORBITS/bridges · dependencies · audit · receipts)
```

Both generated from the same Backside JSON records. The L0–L5 layered
resolutions (above) are the MAP lens on this same data: questions at the
outer ring, the stack is what you land in when you click through.
