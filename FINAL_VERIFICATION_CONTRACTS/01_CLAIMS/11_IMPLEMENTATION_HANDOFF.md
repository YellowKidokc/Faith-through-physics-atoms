# Implement the consolidated CLS contract

Use the existing API/station engine; do not create a second provider client or canonical store. Check Fable/other workers' ownership before edits. This package itself owns only its new proposal directory. Existing dirty/deleted/untracked files are unrelated and must remain untouched.

1. Reconcile the proposal with the live CLS station, the existing source-span validator and active claim schema. Keep its source-reported labels, evidence/proof objects, three-call admission boundary and global IDs intact.
2. Runner supplies source text and hashes, schema/profile versions, existing identities and known target IDs. Select per-paper profiles without reading the entire repository into every request. Save raw request/response separately from parsed records; reject provider truncation and malformed JSON.
3. Run one bounded CLS request using 07_SINGLE_CLAIMS_API_PROMPT.md and 06 schema, then local syntax/anchor/coverage validation. Additional profiles require their field set. Missing reference IDs remain null or a gap. Model must not write execution status or canon fields.
4. Add independent semantic review for atomicity, exact negation, source entailment and plain-line equivalence. Counts and string matches alone do not establish completeness. A single call's internal discovery is not a blinded pipeline receipt.
5. Generate one HTML Claims panel from accepted candidate records, showing core fields first, specialist profiles expandable and missing burdens visible. Link supporting record owners; do not duplicate raw Evidence/Proof/Process bodies here. Add the common-sense question and CLS grade ceiling.
6. Pilot one real bounded source first, preserve prior reviews and compare to the original source. Store the runner's input hashes, provider finish state and validation result. Explicitly distinguish proposal completeness from research completion. No canon changes.

No provider call was made in preparing this packet. Wiring, live provider behavior, maximum input size and corpus-wide semantic coverage still require validation. Evidence consolidation is a separate follow-on assignment.
