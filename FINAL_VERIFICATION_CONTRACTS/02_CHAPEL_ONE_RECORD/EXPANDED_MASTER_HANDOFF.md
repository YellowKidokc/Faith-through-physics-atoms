# One full CHAPEL YAML at the top of a paper

Codex · November 22, 2026 · Working contract projection, not canon.

## Open these

- `ONE_RECORD_EXPANDED_MASTER.yaml`: one self-contained YAML surface, generated from the existing contracts.
- `PREVIEW_EXPANDED_MASTER.html`: expandable top-of-page demonstration.
- `CHAPEL_TOP_BLOCK.html`: public-safe field-catalog fragment for the HTML editor.

The master contains the actual paper-record shell, full CLS reference, all thirteen supporting station templates, the runner-receipt template and tool-specific receipt requirements, nineteen claim profiles, the full one-record JSON Schema, the ten-question mapping, the combined model prompt and exact input hashes. All 249 supporting-station payload fields are present. Schema enums and field types are retained; the full field set is not summarized down to a handful of labels.

## What one YAML means

`available_record_templates`, `claim_profiles`, `field_registry` and `validation_schema` describe everything currently declared available. `paper_record` holds the actual paper data. An empty record list is not a fabricated finding. A prototype field is not an assertion that the paper contains it. Unknown, unassessed and inapplicable remain distinct with applicable explanations. The catalog has open extension routes; it does not claim to list every concept any future domain could require.

One bounded API request drafts `paper_record.model_draft`. It does not run Lean, Z3 or Python, write execution receipts or decide canon. Actual executors attach version-bound receipts later and the review summary must be refreshed afterward. Long sources require coverage-accounted batches rather than silent truncation.

## Rendering and integration

`render_record.py` now places the complete expandable block before question 01. Private review includes the actual record plus catalog and retains the `full-yaml` ID. Public mode shows the complete field catalog and unfilled record shell, without exporting actual private records, source excerpts or generated code. The ten existing question IDs are retained. The copy button copies the complete rendered YAML; if clipboard access is blocked it selects the text and instructs Ctrl+C.

For another HTML shell, import `render_complete_block.render_block(record, audience='review')` or `'public'` and place the returned fragment once near the top of the article. The fragment uses `chapel-top-block`, so avoid duplicate insertion. Fable's website/generator was not edited or published by this change. This is the integration handoff, not a claim every live website was updated.

`prepare_request.py` includes the exact expanded YAML in `full_chapel_contract_yaml` and records its hash. It still only prepares a request; it has no provider transport. It requires the existing source bounds and records coverage. A provider adapter must check the full request's context/token limits before sending; the source-character bound alone is not a token guarantee.

## Rebuild and verify

Run `build_expanded_master.py`, then `test_expanded_master.py` and `test_contracts.py` using the existing PyYAML/jsonschema environment. The master is a generated projection: edit the original templates/registries when fields change, then rebuild. Do not maintain a second manually edited set of definitions here. Existing source templates and Claims contracts remain in place.

No API call, scientific/formal execution, manuscript rewrite, naming-registry change or canon promotion was performed. Registered station short codes are preserved; this combined contract is not itself a newly registered API station.
