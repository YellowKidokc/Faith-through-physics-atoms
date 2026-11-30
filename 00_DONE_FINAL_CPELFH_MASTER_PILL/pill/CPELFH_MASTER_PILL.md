# C-P-E-L-F-H master pill

This is the single embeddable doorway to the complete contract. Package state: **DONE FINAL**. That finality applies to the package, not automatically to the truth or canon status of analyzed claims.

```cpe-lfh-master-pill
{
  "pill_schema": "cpe-lfh-master-pill/1.0",
  "pill_id": "CPELFH-MASTER-PILL-001",
  "title": "Claims, Proof, Evidence, Lean 4, Z3, Hypothesis and Falsification",
  "package_state": "DONE_FINAL",
  "canon_state": "PACKAGE_FINALITY_IS_NOT_A_CLAIM_TRUTH_OR_CANON_RULING",
  "purpose": "One embeddable doorway to the complete C-P-E-L-F-H contract and its machine-readable implementation.",
  "contract": {
    "record_schema": "schemas/unified_record.schema.json",
    "category_registry": "registry/category_registry.json",
    "category_sheet": "registry/category_registry.csv",
    "category_registry_sha256": "98e1f2e0f03b3425ad2859ab9d5af945bd9f6db607421f0e657cd45e5707002e",
    "category_count": 418,
    "core_category_count": 169,
    "imported_chapel_field_count": 249,
    "station_count": 13
  },
  "api": {
    "combined_prompt": "prompts/ONE_COMBINED_DRAFT_CALL.md",
    "request_client": "scripts/run_one_call.py",
    "model_scope": "draft_only",
    "execution_receipts_separate": true,
    "human_rulings_separate": true
  },
  "templates": {
    "json": "templates/unified_record.template.json",
    "yaml": "templates/unified_record.template.yaml"
  },
  "verification": {
    "validator": "scripts/validate_record.py",
    "offline_tests": "tests/test_contract.py",
    "manifest": "PACKAGE_MANIFEST.json",
    "provider_calls_in_build": 0,
    "formal_runs_in_build": 0
  },
  "embedding": {
    "markdown": "Embed this pill as a fenced cpe-lfh-master-pill JSON block or link it by ID and SHA-256.",
    "html": "Embed this exact JSON in script[type=application/json].cpe-lfh-master-pill.",
    "examples": [
      "examples/article_01.record.json",
      "examples/article_02.record.json",
      "examples/article_03.record.json"
    ]
  },
  "beacon_protocol": {
    "fields": [
      "have",
      "need",
      "break_if",
      "category_ids",
      "dependency_ids",
      "bridge_candidates"
    ],
    "automatic_matches_are_proposals_only": true,
    "falsification_propagation_requires_accepted_identity_or_isomorphism": true
  },
  "authority_boundaries": [
    "A model may draft but may not invent execution.",
    "Lean and Z3 receipts establish only recorded conditional results.",
    "Evidence existence, fidelity, bearing and truth remain distinct.",
    "Package finality does not declare any contained claim true or canonical."
  ]
}
```
