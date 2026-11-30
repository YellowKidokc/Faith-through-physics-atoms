# Local review commands

Use Python with PyYAML and jsonschema installed. No provider key is needed.

```powershell
python validate_record.py FIXTURES/ONE_RECORD_EXAMPLE.yaml
python test_contracts.py
python prepare_request.py FIXTURES/source.txt NEW_REQUEST_FOLDER
```

Open PREVIEW_PRIVATE_REVIEW.html for the expandable local YAML record. PREVIEW_PUBLIC_SUMMARY.html demonstrates a summary export without internal YAML. These are synthetic fixture projections, not the live website or a verified paper.

To render another reviewed record:

```powershell
python render_record.py YOUR_RECORD.yaml NEW_PREVIEW.html --audience review
```

The scripts do not execute generated Lean, Z3 or Python code, browse sources or make API calls. The prepared request is input for the existing provider runner. Its later response needs schema/anchor checks and semantic review. Real executors attach receipts separately; refresh final review after those runs.
