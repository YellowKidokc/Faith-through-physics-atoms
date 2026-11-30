from pathlib import Path
import copy
import hashlib
import json
import yaml
import jsonschema
from validate_record import validate_record, validate_receipt
from render_record import render

HERE=Path(__file__).resolve().parent

def main():
    record=yaml.safe_load((HERE/'FIXTURES/ONE_RECORD_EXAMPLE.yaml').read_text(encoding='utf-8'))
    checks=[]
    def ok(name,fn):
        fn()
        checks.append({'name':name,'result':'PASS'})
    def reject(name,fn):
        try:fn()
        except (ValueError,KeyError,jsonschema.ValidationError):
            checks.append({'name':name,'result':'REJECTED_AS_EXPECTED'})
        else:raise AssertionError('Incorrect acceptance: '+name)
    def changed(fn):
        r=copy.deepcopy(record);fn(r);return lambda:validate_record(r)
    ok('One paper with all station sections and source anchors',lambda:validate_record(record))
    for p in (HERE/'SCHEMAS').glob('*.json'):
        ok('JSON Schema: '+p.name,lambda p=p:jsonschema.Draft202012Validator.check_schema(json.loads(p.read_text())))
    reject('Model cannot add execution receipts',changed(lambda r:r['model_draft'].update({'runner_receipts':[]})))
    reject('Model cannot grant proof status',changed(lambda r:r['model_draft']['stations']['A-L4'].update({'grade':'RECEIPTED'})))
    reject('Unknown claim link',changed(lambda r:r['model_draft']['stations']['EVD']['records'][0].update({'claim_refs':['C999']})))
    reject('Quote/source mismatch',changed(lambda r:r['model_draft']['stations']['EVD']['records'][0]['source_refs'][0].update({'quote':'not in supplied source'})))
    reject('Incomplete CLS coverage',changed(lambda r:r['model_draft']['claim_bundle']['coverage']['inspected_ranges'][0].update({'end':1})))
    reject('Invalid hidden human ruling',changed(lambda r:r.update({'human_ruling':{'actor':'model','status':'admitted'}})))
    reject('Nonapplicable station cannot invent a result',changed(lambda r:r['model_draft']['stations']['ISO']['records'].append(copy.deepcopy(r['model_draft']['stations']['EVD']['records'][0]))))
    source_hash=record['runner_metadata']['input_manifest'][0]['sha256']
    receipt={
        'receipt_id':'SYNTHETIC.L4.001','station_code':'A-L4','origin':'SYNTHETIC_TEST_FIXTURE',
        'claim_refs':['C001'],'source_sha256':source_hash,'code_sha256':'1'*64,'protocol_sha256':'2'*64,
        'data_hashes':[],'started_at':None,'finished_at':None,'seconds':0,
        'environment_ref':'synthetic','command':'not executed','exit_code':0,'outcome':'PASSED',
        'execution_log_ref':'synthetic only','execution_log_sha256':'3'*64,'stdout_tail':None,'stderr_tail':None,
        'checks_expected':['exact_target','axioms'],'checks_completed':['exact_target','axioms'],
        'alignment_status':'NOT_ASSESSED','what_checked':['Synthetic contract fixture'],
        'what_not_proved':['Any actual theorem or scientific claim'],
        'tool_details':{'expected_targets':['t'],'target_results':[{'name':'t','compiled':True,'axioms_query_exit':0,'axioms':[],'sorry_present':False}]},
        'independent_checks':[],'reviewer':None}
    ok('Synthetic receipt shape only',lambda:validate_receipt(receipt,{source_hash},allow_synthetic=True))
    reject('Synthetic receipt cannot stand in for a run',lambda:validate_receipt(receipt,{source_hash}))
    def badreceipt(fn):
        r=copy.deepcopy(receipt);fn(r)
        return lambda:validate_receipt(r,{source_hash},allow_synthetic=True)
    reject('Old source hash',badreceipt(lambda r:r.update({'source_sha256':'f'*64})))
    reject('Lean failed axiom query',badreceipt(lambda r:r['tool_details']['target_results'][0].update({'axioms_query_exit':1})))
    reject('Lean missing target results',badreceipt(lambda r:r['tool_details'].update({'target_results':[]})))
    reject('Lean sorryAx',badreceipt(lambda r:r['tool_details']['target_results'][0].update({'axioms':['sorryAx']})))
    reject('Execution log hash missing',badreceipt(lambda r:r.update({'execution_log_sha256':None})))
    reject('Expected checks missing',badreceipt(lambda r:r.update({'checks_completed':[]})))
    reject('Z3 unknown cannot pass',badreceipt(lambda r:r.update({'station_code':'A-Z3','tool_details':{'query_results':[{'actual':'unknown','expected':'unsat'}],'control_results':[{'actual':'sat','expected':'sat'}]}})))
    reject('Python failed control cannot pass',badreceipt(lambda r:r.update({'station_code':'A-PY','tool_details':{'result_artifact_hashes':['4'*64],'control_results':[{'matched_expected':False}]}})))
    public=render(record,'public');private=render(record,'review')
    def assert_true(condition):
        if not condition:raise AssertionError('Projection check failed')
    ok('Ten question anchors',lambda:assert_true(all('id="question-'+str(i).zfill(2)+'"' in private for i in range(1,11))))
    ok('Expandable private YAML',lambda:assert_true('id="full-yaml"' in private and '<pre>' in private))
    public_probe=copy.deepcopy(record)
    public_probe['model_draft']['scope']='PRIVATE_SCOPE_NOT_FOR_PUBLIC'
    ok('Public field catalog excludes actual private record',lambda:assert_true('id="full-yaml"' not in public and 'PUBLIC_FIELD_CATALOG_AND_UNFILLED_RECORD_SHELL' in public and 'PRIVATE_SCOPE_NOT_FOR_PUBLIC' not in render(public_probe,'public')))
    (HERE/'PREVIEW_PRIVATE_REVIEW.html').write_text(private,encoding='utf-8')
    (HERE/'PREVIEW_PUBLIC_SUMMARY.html').write_text(public,encoding='utf-8')
    result={'status':'PASS','checks':checks,'count':len(checks),'provider_calls':0,
            'Lean_Z3_scientific_Python_executed':False,
            'scope':'Schema, literal anchors, coverage, links, receipt-consistency rejection and HTML projection tests. Synthetic receipts are not actual executions.'}
    (HERE/'RECEIPTS/CONTRACT_TEST_RESULTS.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({'status':'PASS','checks':len(checks),'provider_calls':0}))

if __name__=='__main__':main()
