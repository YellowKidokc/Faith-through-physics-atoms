# CODEX HANDOFF: one YAML schema for everything (Oct 25, 2026)

## Goal
David wants every paper, node, and claim to carry its classifications in YAML, so the paper card, the fold-out records under each argument step, the vector index, and the living site all read the **same** fields. This repo already has the foundation: **pills** (`canon\pills\`, including `claim-evidence\`), the definition registry, and the Mothership design (Sept 22). Do not invent a parallel system. **Extend the pill.**

## Read first (and write a short read receipt before changing anything)
1. The existing pill files and whatever spec defines them (search for PILL_SPEC, pillforge.py, DEFINITION_REGISTRY, ADDRESS_SPEC; `canon\pills\knowledge-bank.v1.pill.yaml`).
2. `C:\theophysics\OPUS\AXIOMS\NODE_ARCHITECTURE_rev25.md`: the frozen Node Architecture. Section 5 has the **five tags** (system part; composition level 0-4; claim role; warrant, kept separate from role; register). Section 4: node vs claim vs proof are separate things.
3. The paper templates v2.1: `C:\Users\David\Documents\faiththruphysics.com\10_VAULTS\_Theophysics_v5\04_THEOPYHISCS\FORMAL_PAPERS\__DO_THIS_EVERY_PAPER\v2.1_2026-10-25\` (fields `canon_status`, `strength_label`, `scores_source`).
4. The Lowe Standard: `H:\Desktop\HAWKING_DAVID_RESPONSE_CASE_2026-08-13\THE_LOWE_STANDARD.md` and `LOWE_STANDARD_TEMPLATE_v1.md` (Claim, Stakes, Walk, Kill, Honest Blanks, Receipts, Stance; its six-axis classification).
5. The claim taxonomy: `C:\Users\David\Desktop\AI Crew\CLAIM_TAXONOMY_LAYERS_AND_DUAL_CLASSIFICATION.md` (four layers of logical role, theorem subtypes, dual classification by logical role + ontological domain, the Q13-Q16 obstruction questions, the Excel columns, and a crosswalk to the Node Architecture's five tags). Include its fields in the field map.
6. The living-site design: `C:\Users\David\Documents\faiththruphysics.com\10_VAULTS\Theophysics first principles to God\06_THE_LIVING_SITE_DESIGN.md` (cards with IDs and metadata; status tagging is essential).
7. The Spiritual Terms Atlas: `C:\Users\David\theophysics-read\Spiritual_Terms_Atlas_CANONICAL.md` (canonical derivation registry, Aug 22; status vocabulary LOCKED / TESTED / PARTIAL / OPEN / CANDIDATE / NEEDS_RULING). Reconcile its status words with canon_status and the strength labels in the field map.

## Canon scanning (David, Oct 25)
David wants canonical references to auto-flag conflicts when the corpus is scanned. This repo's `canon_guard_v0.1.0\` is the natural scanner. In the proposal, list which references canon_guard should check against (at minimum: the Spiritual Terms Atlas, the Node Architecture rev25, David's Oct 25 rulings, the claim taxonomy) and what a flag looks like in the pill v2 schema (e.g. a `conflicts_with` field naming the canonical reference and the line).

## What to produce
A proposal (not a merge) in `_proposals\YAML_UNIFICATION_2026-10-25\`:
1. **A field map:** every classification field across the five sources above, and where they overlap (e.g. the Lowe Standard's six axes vs the Node Architecture's five tags vs the pill's fields). One row per field: name, allowed values, source, keep / merge / drop, reason.
2. **Pill v2 schema** (JSON Schema + an example YAML) with three levels:
   - **Paper card** (the 10-second card / front matter): ground (one sentence), title, paper type, question, claim (one sentence), strength label, canon status, registers, rests on / holds up (node IDs), first kill condition.
   - **Claim record** (the fold-out under each Walk step): claim text, the five tags, strength label (Mechanism / Structure / Conditional / By definition / Negative), canon status (canon / open / retired), evidence and receipts with verification status (machine-verified / peer-reviewed / author-verified / unverified), source span.
   - **Node record** stays the fat record the pill projects from; never copied.
3. **Migration plan** for the existing pills: what maps automatically, what needs a human ruling.
4. **Rendering note:** in HTML each claim record renders as an expandable panel; in Obsidian, front matter only at the top of a file, so per-step records go in a folding callout with a YAML code block (note: Dataview can't query YAML inside code blocks; list the fields that should also appear as `key:: value` inline fields if David wants them queryable).

## Rules
- Work on a new branch: `yaml-unification-2026-10-25`. The current branch is `OBS-Plugin-Final-Claude`; don't commit there.
- Proposals only. Per the Mothership design, automation writes **proposed**; only David's merge writes canonical.
- **Strength labels and status are never inferred to be stronger than the source says.** If a field can't be filled from the source, leave it empty or `unknown`; never guess.
- AI-generated scores, if any carry over, are marked `scores_source: AI-proposed`.
- Stop after the proposal and report: the field map summary, the conflicts that need David's ruling, and anything in the existing pills that contradicts the Node Architecture.
