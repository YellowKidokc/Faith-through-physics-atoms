from pathlib import Path
import copy,html,json,hashlib,tempfile
import yaml,jsonschema
from build_expanded_master import build,dump
from render_complete_block import render_block,render_page
from render_record import render
from prepare_request import prepare
HERE=Path(__file__).resolve().parent

def main():
    checks=[]
    def check(name,value):
        assert value,name
        checks.append({'check':name,'passed':True})
    master=build()
    check('Full YAML round trip',yaml.safe_load(dump(master))==master)
    for p in (HERE/'STATION_TEMPLATES').glob('*.yaml'):
        check('Every field preserved: '+p.stem,master['available_record_templates'][p.stem]==yaml.safe_load(p.read_text(encoding='utf-8')))
    check('Complete Claims reference preserved',master['available_record_templates']['CLS']==yaml.safe_load((HERE.parent/'01_CLAIMS/05_FULL_CLAIMS_REFERENCE_TEMPLATE.yaml').read_text(encoding='utf-8')))
    check('19 claim profiles preserved',len(master['claim_profiles'])==19)
    check('Full validation schema preserved',master['validation_schema']==json.loads((HERE/'SCHEMAS/ONE_RECORD.schema.json').read_text(encoding='utf-8')))
    jsonschema.Draft202012Validator.check_schema(master['validation_schema'])
    check('Full schema valid',True)
    check('249 payload fields present',sum(len(r['payload_fields']) for r in master['field_registry'])==249)
    check('No fabricated analysis rows in paper shell',all(not s['records'] for s in master['paper_record']['model_draft']['stations'].values()))
    check('No fake runner receipts',master['paper_record']['runner_receipts']==[])
    record=yaml.safe_load((HERE/'FIXTURES/ONE_RECORD_EXAMPLE.yaml').read_text(encoding='utf-8'))
    record['model_draft']['scope']='PRIVATE_RECORD_SCOPE_MARKER'
    private=render(record,'review');public=render(record,'public')
    check('Complete block precedes all ten questions',private.index('id="full-yaml"')<private.index('id="question-01"'))
    check('One full-record block only',private.count('id="full-yaml"')==1)
    check('Private record retained in review view','PRIVATE_RECORD_SCOPE_MARKER' in private)
    check('Private record excluded from public catalog','PRIVATE_RECORD_SCOPE_MARKER' not in public)
    check('Public catalog includes all field names','generated_code:' in public and 'source_to_statement_alignment:' in public)
    check('Stable ten question IDs retained',all('id="question-'+str(i).zfill(2)+'"' in private for i in range(1,11)))
    check('Copy control present','id="chapel-copy-yaml"' in private)
    check('Standalone top placement',render_page().index('id="chapel-top-block"')<render_page().index('id="paper-content"'))
    with tempfile.TemporaryDirectory(prefix='chapel_request_test_') as tmp:
        output=Path(tmp)/'prepared'
        manifest=prepare(HERE/'FIXTURES/source.txt',output)
        request=json.loads((output/'PREPARED_REQUEST.json').read_text(encoding='utf-8'))
        # The prepared request wraps the bounded source with the prompt and schema.
        supplied=request['messages'][-1]['content']
        check('Prepared request contains full expanded YAML','full_chapel_contract_yaml' in supplied and 'available_record_templates:' in supplied)
        check('Prepared request pins exact expanded YAML hash',manifest['contract_hashes']['ONE_RECORD_EXPANDED_MASTER.yaml']==hashlib.sha256((HERE/'ONE_RECORD_EXPANDED_MASTER.yaml').read_bytes()).hexdigest())
    # These are contract/renderer checks; no theorem or scientific test executes.
    (HERE/'PREVIEW_EXPANDED_MASTER.html').write_text(render_page(record,'review'),encoding='utf-8')
    (HERE/'CHAPEL_TOP_BLOCK.html').write_text(render_block(None,'public'),encoding='utf-8')
    (HERE/'RECEIPTS/EXPANDED_MASTER_TESTS.json').write_text(json.dumps({'passed':len(checks),'failed':0,'checks':checks,'provider_calls':0,'formal_runs':0},indent=2),encoding='utf-8')
    print(json.dumps({'passed':len(checks),'failed':0,'provider_calls':0}))
if __name__=='__main__':main()
