"""Validate candidate records and receipt consistency; never execute generated code."""
from pathlib import Path
import copy
import hashlib
import importlib.util
import json
import yaml
import jsonschema

HERE = Path(__file__).resolve().parent
CLAIMS = HERE.parent / '01_CLAIMS'
SCHEMA = json.loads((HERE / 'SCHEMAS/MODEL_DRAFT.schema.json').read_text(encoding='utf-8'))
RECEIPT_SCHEMA = json.loads((HERE / 'SCHEMAS/RUNNER_RECEIPT.schema.json').read_text(encoding='utf-8'))

def source_texts(record):
    result = {}
    for source in record['runner_metadata']['input_manifest']:
        if source['source_id'] in result:
            raise ValueError('Duplicate source ID')
        if 'text' not in source:
            raise ValueError('Source text required for literal-anchor validation')
        result[source['source_id']] = source['text']
        # This fixture uses UTF-8 bytes. Real inputs must preserve the runner's
        # original-byte hash separately from any decoded/normalized text hash.
        if source.get('text_sha256'):
            if hashlib.sha256(source['text'].encode('utf-8')).hexdigest() != source['text_sha256']:
                raise ValueError('Decoded text hash mismatch')
    return result

def validate_draft(draft, sources):
    jsonschema.Draft202012Validator(SCHEMA).validate(draft)
    spec = importlib.util.spec_from_file_location('shared_claims_validator', CLAIMS / '10_VALIDATE_CLAIMS.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.validate(draft['claim_bundle'], sources)
    claim_ids = {c['local_id'] for c in draft['claim_bundle']['claims']}
    existing = {c['existing_claim_ref'] for c in draft['claim_bundle']['claims'] if c['existing_claim_ref']}
    allowed = claim_ids | existing
    seen = set()
    for station, data in draft['stations'].items():
        if data['state'] == 'not_applicable' and (data['records'] or not data['missing_information']):
            raise ValueError('Nonapplicable station needs an explicit reason and no invented records')
        for row in data['records']:
            if row['local_record_id'] in seen:
                raise ValueError('Duplicate station record ID')
            seen.add(row['local_record_id'])
            if row['applicability'] == 'not-applicable' and not row['reason']:
                raise ValueError('Nonapplicable row needs a reason')
            if not set(row['claim_refs']).issubset(allowed):
                raise ValueError('Unresolved target claim ID')
            for ref in row['source_refs']:
                if ref['source_id'] not in sources:
                    raise ValueError('Unknown source reference')
                if ref['quote'] and ref['quote'] not in sources[ref['source_id']]:
                    raise ValueError('Station quote does not occur in source')
    return {'schema': 'PASS', 'anchors': 'PASS', 'claim_links': 'PASS',
            'semantic_entailment': 'NOT_ESTABLISHED', 'execution': 'NOT_PERFORMED'}

def validate_receipt(receipt, allowed_hashes, allow_synthetic=False):
    jsonschema.Draft202012Validator(RECEIPT_SCHEMA).validate(receipt)
    if receipt['source_sha256'] not in allowed_hashes:
        raise ValueError('Receipt applies to a different source version')
    if receipt['origin'] == 'SYNTHETIC_TEST_FIXTURE' and not allow_synthetic:
        raise ValueError('Synthetic receipt cannot stand in for execution')
    if receipt['outcome'] != 'PASSED':
        return {'outcome': receipt['outcome'], 'claim_verification': 'NOT_ESTABLISHED'}
    if receipt['exit_code'] != 0 or not receipt['code_sha256'] or not receipt['execution_log_sha256']:
        raise ValueError('Successful execution requires exit zero, code and full-log hashes')
    if not receipt['checks_expected'] or set(receipt['checks_expected']) != set(receipt['checks_completed']):
        raise ValueError('Successful execution lacks complete expected checks')
    details = receipt['tool_details']
    if receipt['station_code'] == 'A-L4':
        targets = details.get('expected_targets', [])
        results = details.get('target_results', [])
        if not targets or len(set(targets)) != len(targets):
            raise ValueError('Lean expected targets absent or duplicated')
        if len(results) != len(targets) or {r['name'] for r in results} != set(targets):
            raise ValueError('Lean target coverage incomplete')
        for result in results:
            if result.get('compiled') is not True or result.get('axioms_query_exit') != 0:
                raise ValueError('Lean target compilation or axiom query failed')
            if result.get('sorry_present') is not False or 'axioms' not in result:
                raise ValueError('Incomplete Lean proof or missing axiom output')
            if 'sorryAx' in result['axioms']:
                raise ValueError('Lean proof uses sorryAx')
    elif receipt['station_code'] == 'A-Z3':
        queries = details.get('query_results', [])
        controls = details.get('control_results', [])
        if not queries or not controls:
            raise ValueError('Z3 query/control results absent')
        for result in queries + controls:
            if result.get('actual') not in {'sat', 'unsat'} or result.get('actual') != result.get('expected'):
                raise ValueError('Z3 query unknown, failed or mismatched')
    elif receipt['station_code'] == 'A-PY':
        controls = details.get('control_results', [])
        if not details.get('result_artifact_hashes') or not controls:
            raise ValueError('Python result artifacts or controls absent')
        if any(c.get('matched_expected') is not True for c in controls):
            raise ValueError('Python control failed')
    return {'execution_receipt_consistency': 'PASS', 'source_alignment': receipt['alignment_status'],
            'truth_or_domain_identification': 'NOT_ESTABLISHED'}

def validate_record(record):
    schemas = HERE / 'SCHEMAS/ONE_RECORD.schema.json'
    jsonschema.Draft202012Validator(json.loads(schemas.read_text(encoding='utf-8'))).validate(record)
    sources = source_texts(record)
    result = validate_draft(record['model_draft'], sources)
    hashes = {s['sha256'] for s in record['runner_metadata']['input_manifest']}
    for receipt in record['runner_receipts']:
        validate_receipt(receipt, hashes)
    return result

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('record', type=Path)
    args = parser.parse_args()
    print(json.dumps(validate_record(yaml.safe_load(args.record.read_text(encoding='utf-8'))), indent=2))
