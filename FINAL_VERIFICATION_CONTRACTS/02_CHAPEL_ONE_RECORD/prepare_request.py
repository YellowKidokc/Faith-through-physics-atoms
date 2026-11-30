"""Prepare one bounded dossier request. No credentials, provider calls or code execution."""
from pathlib import Path
import argparse
import hashlib
import json
HERE=Path(__file__).resolve().parent

def prepare(source,output,max_chars=30000):
    raw=source.read_bytes()
    text=raw.decode('utf-8-sig')
    if len(text)>max_chars:
        raise ValueError('Source exceeds this request bound; make coverage-accounted batches. No truncation occurred.')
    prompt=HERE/'PROMPTS/ONE_COMBINED_REVIEW_CALL.md'
    schema=HERE/'SCHEMAS/MODEL_DRAFT.schema.json'
    fields=HERE/'FIELD_REGISTRY.json'
    claims=HERE.parent/'01_CLAIMS/04_PROFILE_CATALOG.json'
    expanded=HERE/'ONE_RECORD_EXPANDED_MASTER.yaml'
    if not expanded.is_file():
        raise ValueError('Build ONE_RECORD_EXPANDED_MASTER.yaml before preparing the combined request.')
    manifest={'status':'PREPARED_NOT_SENT','source_id':'source-001','source_path':str(source.resolve()),
              'source_sha256':hashlib.sha256(raw).hexdigest(),'text_sha256':hashlib.sha256(text.encode('utf-8')).hexdigest(),
              'source_characters':len(text),'provider_calls':0,
              'contract_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prompt,schema,fields,claims,expanded)}}
    payload={'input_manifest':manifest,'sources':[{'source_id':'source-001','text':text,'available_range':{'start':0,'end':len(text)}}],
             'known_definition_records':[],'known_link_targets':[],'historical_receipt_excerpts':[],
             'station_field_registry':json.loads(fields.read_text(encoding='utf-8')),
             'claim_profile_catalog':json.loads(claims.read_text(encoding='utf-8')),
             'full_chapel_contract_yaml':expanded.read_text(encoding='utf-8'),
             'output_schema':json.loads(schema.read_text(encoding='utf-8'))}
    request={'messages':[{'role':'system','content':prompt.read_text(encoding='utf-8')},
                         {'role':'user','content':json.dumps(payload,ensure_ascii=False,separators=(',',':'))}],
             'routing':'Adapter input for the existing provider runner. This wrapper is not itself a provider-specific HTTP body.',
             'status':'PREPARED_NOT_SENT'}
    output.mkdir(parents=True,exist_ok=False)
    (output/'INPUT_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    (output/'PREPARED_REQUEST.json').write_text(json.dumps(request,ensure_ascii=False,indent=2),encoding='utf-8')
    return manifest

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--max-chars',type=int,default=30000)
    args=parser.parse_args()
    print(json.dumps(prepare(args.source,args.output,args.max_chars),indent=2))
