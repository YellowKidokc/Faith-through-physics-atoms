from pathlib import Path
import json,copy
import jsonschema
HERE=Path(__file__).resolve().parent
SCHEMA=json.loads((HERE/'06_SINGLE_CALL_OUTPUT.schema.json').read_text(encoding='utf-8'))
def validate(payload,sources):
 jsonschema.Draft202012Validator(SCHEMA).validate(payload)
 seen=set()
 for c in payload['claims']:
  if c['local_id'] in seen:raise ValueError('Duplicate local claim ID')
  seen.add(c['local_id'])
  selected={c['classification']['primary_profile'],*c['classification']['additional_profiles']}
  if not selected.issubset(c['profile_details']):raise ValueError('Missing selected profile details')
  if set(c['profile_details'])!=selected:raise ValueError('Unselected profile details')
  for span in c['source_spans']:
   text=sources[span['source_id']]
   if not 0<=span['start']<span['end']<=len(text):raise ValueError('Source range outside text')
   if text[span['start']:span['end']]!=span['quote']:raise ValueError('Quote/source mismatch')
  # Source normalization may differ from raw wording, but raw text needs its own literal anchor.
  if c['raw_statement'] and not any(c['raw_statement'] in sources[s['source_id']] for s in c['source_spans']):raise ValueError('Unanchored raw assertion')
 for n in payload['nonclaim_candidates']:
  for span in n['source_spans']:
   text=sources[span['source_id']]
   if not 0<=span['start']<span['end']<=len(text) or text[span['start']:span['end']]!=span['quote']:raise ValueError('Nonclaim quote mismatch')
 for span in payload['coverage']['inspected_ranges']+payload['coverage']['omitted_ranges']:
  text=sources[span['source_id']]
  if not 0<=span['start']<span['end']<=len(text):raise ValueError('Coverage outside source')
 covered=set(payload['coverage']['source_ids'])
 if covered!=set(sources):raise ValueError('Source coverage IDs do not match input packet')
 for key,text in sources.items():
  intervals=sorted((s['start'],s['end']) for s in payload['coverage']['inspected_ranges']+payload['coverage']['omitted_ranges'] if s['source_id']==key)
  end=0
  for start,stop in intervals:
   if start!=end:raise ValueError('Coverage gap or overlap')
   end=stop
  if end!=len(text):raise ValueError('Unaccounted source range')
 if payload['coverage']['status']=='complete' and payload['coverage']['omitted_ranges']:raise ValueError('Complete coverage cannot omit ranges')
 return {'claim_count':len(seen),'syntactic_and_anchor_checks':'PASS','semantic_completeness':'NOT_ESTABLISHED','execution_verification':'NOT_PERFORMED'}
def main():
 example=json.loads((HERE/'08_FILLED_PROFILE_EXAMPLES.json').read_text(encoding='utf-8'))
 sources={'fixture':(HERE/'08_ILLUSTRATIVE_INPUT.txt').read_text(encoding='utf-8')}
 tests=[{'name':'19 illustrative burden profiles','outcome':validate(example,sources)}]
 changes={
  'forged_machine_status':lambda p:p['claims'][0].update({'verification_status':'machine-checked'}),
  'admission_attempt':lambda p:p.update({'canon_status':'admitted'}),
  'quote_mismatch':lambda p:p['claims'][0]['source_spans'][0].update({'quote':'not the source'}),
  'duplicate_local_id':lambda p:p['claims'][1].update({'local_id':'C001'}),
  'selected_profile_missing':lambda p:p['claims'][0]['profile_details'].clear(),
  'scope_coverage_missing':lambda p:p['coverage']['inspected_ranges'][0].update({'end':10}),
  'propagation_attempt':lambda p:p['claims'][0]['links'].append({'relation':'depends_on','target_ref':'known','target_version':None,'basis':'example','status':'PROPOSED','propagates':True}),
  'review_promotion':lambda p:p['claims'][0]['review'].update({'state':'APPROVED'})}
 for name,change in changes.items():
  p=copy.deepcopy(example);change(p)
  try:validate(p,sources)
  except (ValueError,KeyError,jsonschema.ValidationError):tests.append({'name':name,'outcome':'REJECTED_AS_EXPECTED'})
  else:raise AssertionError(name+' was wrongly accepted')
 receipt={'status':'PASS','tests':tests,'provider_calls':0,'limits':'Validates structure, literal anchors and coverage accounting; not entailment, actual exhaustive extraction, source credibility or formal proof.'}
 (HERE/'10_VALIDATION_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({'status':'PASS','checks':len(tests),'example_claims':len(example['claims']),'provider_calls':0}))
if __name__=='__main__':main()
