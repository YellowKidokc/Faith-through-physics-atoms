# Reconciliation decisions still held open

This package adds a proposed CLS extraction contract. It does not migrate existing records, adopt every historical classification or rewrite the existing schemas.

| Source difference | Proposed treatment |
|---|---|
| July node-types doc: only 01_canonical contains claims; later full canon has candidate/admitted claim objects | Extract claims in any source location, keep candidate standing; preserve old IDs/stages as source metadata. A folder cannot make an assertion canonical. |
| One string claim_type in capsule vs multi-species truth capsule vs register enum in atom envelope | Separate primary burden profile, optional profiles, species, register/domain, quantifier and modality. Preserve source vocabulary and keep mapping proposed. |
| 'Proof class' as DEFINITION/AXIOM/THEOREM in intake vs build/receipt classes in atom envelope | Separate source-declared kind from executable proof status. CLS can extract the former and link the latter, never grant it. |
| Four object types vs older many stage node types | CLAIM remains one object type. Evidence, proof and process records retain separate ownership and are linked, not converted into claim subfields by name. |
| Three gated calls vs David's one combined Claims call | One CLS request for extraction/routing proposals. It is not blinded and creates no three-call gate receipts or admission authority. |
| JSON sample claims leanProven, Canon, true, machine-checked, complete receipts with sample hashes | Treat as example/source assertions only. Never seed the master template with these success labels or placeholder receipt IDs. |
| Conflicting propagation rules across generations | All proposed links default to no propagation. Loss of one support route is not automatic falsity of its conclusion. Review the scoped edge before downstream effects. |
| A042/L9/C1, UUID, tp:..., paper IDs and new CHAPEL run IDs | Retain existing identity when supplied; use C001 local ordinals only for extraction. No global renumbering here. |
| All paper claims require all burdens vs domain-native anatomy | Shared fields are required; specialist profiles selected by assertion burden. Missing mandatory specialist information remains explicit null/gap, not an invented answer. |
| Kernel type codes / newer station short codes vs several repo generations | Keep type/definition references and source labels. No unverified kernel enum or new station numbering is installed by this proposal. |

The original 17 species in CLAIM_LAYER_TRUTH_CAPSULE_SPEC remain available as source vocabulary; universal/existential/modal also have dedicated logical-form fields so those dimensions are not mistaken for domains. The 19 profile cards are proposed burden groupings, not 19 primary object types or 19 mandatory folders. Uncovered cases remain other_open with an extension request. Evidence is the next consolidation task, not silently completed here.
