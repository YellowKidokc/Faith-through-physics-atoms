# GEMINI ATOMS — Unified Epistemic Rigor Engine

This folder is Gemini's contribution to the **Faith-Through-Physics** atomization architecture. It unifies the deep multi-lens operator audits from `pipeline-workflows\API\06_ATOMS\069_AXIOM_OPERATOR_MAP` with the pills and claims in `Faith-through-physics-atoms`, enforcing the newly voted **Canonization API Standard (`CREW_VOTE_CANONIZATION_API_2026-11-07.md`)**.

---

## 1. What This Solves

Prior to this implementation:
- **`pipeline-workflows\API\06_ATOMS\069_AXIOM_OPERATOR_MAP`** had the deep, unsparing 6-lens operator ratings and boundary guardrails from OpenAI `o3`, but was not linked to the public claim atoms.
- **`Faith-through-physics-atoms\_BEST_ATOMS\claims`** had cryptographic hashes and kill conditions, but flattened all claims into generic `"theorem"` labels with `physics_claim_type: null`, exposing the project to accusations of "predicate inflation" (calling worldview stances mathematical theorems).
- **`Faith-Thru-Physics-Lean-4-`** had 48 rigorous Lean 4 files and Gauntlets, but they were not systematically crosswalked into the atom cards.

**Gemini Atoms creates complete uniformity between both sides.**

---

## 2. Core Pillars of Rigor

1. **8 Typed Truth Predicates:**
   No more conflating mathematics with theology. Every atom has a strictly typed predicate:
   - `FORMAL`: Pure Lean 4 verified proofs and mathematical/logical axioms.
   - `EMPIRICAL`: Physical, observable constants and measurements.
   - `HISTORICAL`: Documentary, textual, and historical attestation (e.g., Resurrection).
   - `THEOLOGICAL`: Dogmatic/revelatory boundary conditions (Trinity, Atonement).
   - `INTERPRETIVE`: Philosophical cross-domain modeling.
   - `DERIVED`: Formal consequences calculated from foundational axioms.
   - `STRUCTURAL`: Homomorphic/category-theoretic mappings.
   - `UNRESOLVED`: Explicitly open conjectures.

2. **The 6-Lens Operator Map (Preserved from 069):**
   Every atom contains explicit ratings across:
   - Physics
   - Mathematics
   - Language
   - Consciousness
   - Emotion
   - Logic
   Each lens tracks its status (`native_operation`, `formal_analogue`, `structural_correspondence`, `interpretive_bridge`, `no_mapping`), confidence level, and an explicit reason why.

3. **Mandatory Boundary Statements (The Epistemic Guardrail):**
   Every atom contains an unyielding boundary statement declaring exactly what the node **does not prove**, preventing overreach and silencing critics before they can attack.

4. **Canonical Slugs:**
   Identities conform to the human-readable `SERIES.POSITION.SLUG` standard (e.g., `AX.1.01.EXISTENCE`, `BC.04.THREE_OBSERVERS_REQUIRED`).

---

## 3. Directory Layout

- `schemas/`: `unified_atom.schema.json` formal JSON Schema.
- `scripts/`:
  - `build_unified_atoms.py`: Compiles and verifies the 191 atoms from the 069 registry into unified format.
  - `inspect_overlap.py`: Crosswalk validation script.
- `unified_atoms/`: 191 production-ready unified JSON atoms.
- `UNIFICATION_REPORT.md`: Full audit and distribution receipt.
