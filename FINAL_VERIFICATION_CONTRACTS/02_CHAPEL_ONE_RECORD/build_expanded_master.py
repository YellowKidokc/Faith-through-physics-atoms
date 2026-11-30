"""Generate one complete YAML projection of existing CHAPEL contracts; no API."""
from pathlib import Path
import hashlib
import json
import yaml

HERE=Path(__file__).resolve().parent
CLAIMS=HERE.parent/'01_CLAIMS'

class FullDumper(yaml.SafeDumper):
    def ignore_aliases(self,data):return True

def text_representer(dumper,value):
    return dumper.represent_scalar('tag:yaml.org,2002:str',value,style='|' if '\n' in value else None)
FullDumper.add_representer(str,text_representer)

def dump(value):return yaml.dump(value,Dumper=FullDumper,sort_keys=False,allow_unicode=True,width=100)

def build():
    inputs=[]
    def load(p,kind='yaml'):
        b=p.read_bytes();inputs.append({'path':str(p.relative_to(HERE.parent)),
            'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
        s=b.decode('utf-8-sig')
        return json.loads(s) if kind=='json' else s if kind=='text' else yaml.safe_load(s)
    shell=load(HERE/'ONE_RECORD_FULL_TEMPLATE.yaml')
    registry=load(HERE/'FIELD_REGISTRY.json','json')
    templates={}
    for p in sorted((HERE/'STATION_TEMPLATES').glob('*.yaml')):
        templates[p.stem]=load(p)
    assert set(templates)=={r['station_code'] for r in registry}|{'RUNNER_RECEIPT'}
    master={
        'contract':{'schema':'chapel-expanded-master/proposal-1','standing':'UNDER_FINAL_REVIEW',
            'artifact_kind':'GENERATED_REFERENCE_AND_PAPER_RECORD_SHELL',
            'purpose':'One expandable YAML surface; all declared fields available, actual paper rows separate.',
            'generated_from':'Existing CHAPEL/Claims contracts; not a new station taxonomy.',
            'catalog_is_not_a_completed_assessment':True,
            'unused_fields':'Keep available in catalog; record unknown/not_assessed/not_applicable with reason on actual applicable records.',
            'model_write_scope':'paper_record.model_draft only; runner receipts and human rulings are not model output.',
            'single_call_limit':'One bounded call may draft all stations; execution and final receipt-based review are separate.',
            'catalog_completeness':'All currently declared contract fields and schema options. Open-ended extension remains available; not all possible future concepts.'},
        'paper_record':shell,
        'available_record_templates':{'CLS':load(CLAIMS/'05_FULL_CLAIMS_REFERENCE_TEMPLATE.yaml'),**templates},
        'claim_profiles':load(CLAIMS/'04_PROFILE_CATALOG.json','json'),
        'field_registry':registry,
        'ten_questions':load(HERE/'TEN_QUESTIONS_MAP.json','json'),
        'validation_schema':load(HERE/'SCHEMAS/ONE_RECORD.schema.json','json'),
        'combined_model_prompt':load(HERE/'PROMPTS/ONE_COMBINED_REVIEW_CALL.md','text'),
        'source_manifest':inputs}
    # No source mutation, provider use, execution or governance promotion.
    return master

def main():
    master=build();data=dump(master)
    path=HERE/'ONE_RECORD_EXPANDED_MASTER.yaml'
    path.write_text('# GENERATED FROM EXISTING CONTRACTS — edit the source templates, then rebuild.\n'+data,encoding='utf-8')
    count=sum(len(r['payload_fields']) for r in master['field_registry'])
    result={'status':'BUILT','master':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'station_payload_fields':count,'supporting_stations':len(master['field_registry']),
        'claim_profiles':len(master['claim_profiles']),'template_sections':len(master['available_record_templates']),
        'includes_full_validation_schema':True,'includes_runner_receipt_template':True,'provider_calls':0,
        'source_files_changed':0,'standing_promotions':0,'input_manifest':master['source_manifest']}
    (HERE/'RECEIPTS/EXPANDED_MASTER_BUILD.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k!='input_manifest'},indent=2))
if __name__=='__main__':main()
