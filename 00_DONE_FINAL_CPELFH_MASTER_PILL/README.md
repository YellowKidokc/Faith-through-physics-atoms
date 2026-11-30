# Unified C-P-E-L-F-H contract

Status: proposal for David's review. Nothing here changes canon or claims that a model executed Lean, Z3, Python, experiments, or source retrieval.

This package turns Claim, Proof, Evidence, Lean 4, Z3, Hypothesis, and Falsification into one interoperable record. Its central rule is simple:

> Every registered category is accounted for on every run. A category may be applicable, not applicable, unknown, or not assessed, but it may not silently disappear.

That is how breadth remains rigorous. The registry may grow to hundreds or thousands of classifications without forcing false content into a paper. The API returns a complete applicability matrix, while substantive records are created only where the source supports them.

## Start here

1. Read `docs/DEFINITIVE_CONTRACT_AND_API_ARCHITECTURE.md`.
2. Inspect `registry/category_registry.json` and `templates/unified_record.template.json`.
3. Use `prompts/ONE_COMBINED_DRAFT_CALL.md` for the model-owned draft.
4. Use `scripts/run_one_call.py --dry-run ...` to prepare a request without spending money.
5. Validate a record with `python scripts/validate_record.py RECORD.json`.
6. Run the full offline suite with `python tests/test_contract.py`.
7. Inspect `examples/` for three Markdown and three HTML projections tied to existing source files.

## Authority boundaries

- The model may extract, classify, propose, and identify gaps.
- The runner owns source hashes, provider/model identity, cost, timing, validation, and execution receipts.
- Lean, Z3, and Python outcomes require separate real execution receipts.
- A formal pass proves only the encoded conditional statement under recorded assumptions.
- Matchmaking creates proposed links. It does not merge records, propagate falsification, or grant canon.
- David controls admission, canon, publication wording, and final placement.

## Reused foundations

The builder imports the existing CHAPEL field registry from `D:\GitHub\Faith-through-physics-atoms` read-only. That registry currently contains 13 stations and 249 payload fields. This package adds a cross-cutting classification registry and the rule that every category must receive an applicability state.

Run `python scripts/build_package.py` to refresh generated artifacts and the source manifest. The builder never edits the atoms repository or the original demonstration articles.

