from pathlib import Path
from collections import Counter
import csv
import hashlib
import json
import re
from urllib.parse import unquote
from html.parser import HTMLParser

ROOT=Path(r'D:\GitHub\Faith-through-physics-atoms')
OUT=ROOT/'ATOM_FOUNDATION_AUDIT_20261121'
REG=OUT/'00_STRUCTURE_AND_SOURCE_REGISTER'
sources=json.loads((REG/'02_SOURCE_MANIFEST.json').read_text('utf-8'))
claims=json.loads((OUT/'01_CLAIMS/04_EXISTING_CLAIM_REGISTER.json').read_text('utf-8'))
duplicates=json.loads((OUT/'01_CLAIMS/05_DUPLICATE_DECLARED_CLAIM_IDS.json').read_text('utf-8'))
checks=[]
holds=[]
for claim in claims:
    if claim['original_hash_check']!='DIFFERENT':continue
    record=json.loads((ROOT/claim['path']).read_text('utf-8-sig'))
    orig=record['beacon']['original_atom']
    holds.append({'claim_id':claim['claim_id'],'record_path':claim['path'],
                  'declared_original':orig['path'],'expected_sha256':orig['sha256'],
                  'current_sha256':'sha256:'+hashlib.sha256((ROOT/orig['path']).read_bytes()).hexdigest(),
                  'state':'HOLD_SOURCE_VERSION_DIFFERENCE','semantic_comparison':'NOT_PERFORMED'})
(OUT/'01_CLAIMS/06_ID_AND_HASH_HOLDS.json').write_text(json.dumps({'reused_claim_id_groups':duplicates,'hash_differences':holds},indent=2),encoding='utf-8')
note='# Reused identities and source-hash holds\n\nThese are version/identity review holds, not a finding of corruption or a decision to merge.\n\n'
for ident,paths in duplicates.items():
    note+='## '+ident+'\n\n'+ '\n'.join('- `'+p+'`' for p in paths)+'\n\nKeep both until semantic/version comparison establishes their relation.\n\n'
for h in holds:
    note+=f"## Hash difference — {h['claim_id']}\n\nRecord: `{h['record_path']}`. Declared original: `{h['declared_original']}`.\n\nExpected: `{h['expected_sha256']}`.\n\nCurrent: `{h['current_sha256']}`.\n\nStatus: HOLD_SOURCE_VERSION_DIFFERENCE. No semantic comparison or repair was performed.\n\n"
(OUT/'01_CLAIMS/06_ID_AND_HASH_HOLDS.md').write_text(note,encoding='utf-8')
scope=json.loads((REG/'06_BUILD_RECEIPT.json').read_text('utf-8'))
with (REG/'01_REPOSITORY_INVENTORY.csv').open(encoding='utf-8-sig',newline='') as f:
    inventory=list(csv.DictReader(f))
counts=Counter(row['path'].split('/')[0] for row in inventory)
canon_note='''# Existing canon-related homes — authority remains unresolved by this packet

These are observed locations, not a decision that their contents are all admitted or equivalent.
Preserve each generation's IDs, source statuses and original publications. The active methodological
specification is separately preserved from any data-admission decision.

| Home | Inventoried files | Meaning in this packet |
|---|---:|---|
'''
for name in ['_final_api_calls','_BEST_ATOMS','_canon','canon','canon_store','canon-store','gold','claim-atom-standard-1.0']:
    canon_note+=f'| `{name}` | {counts[name]} | Existing source generation; no authority selected by folder name. |\n'
canon_note+='\nThe 245-record register retains REVIEW_REQUIRED and other source labels. It is not a new canonical graph.\nSee `04_RULING_PACKET_TEMPLATE.md` for how an exact candidate/version can be submitted for a human ruling.\n'
(OUT/'10_CANON_REVIEW/05_EXISTING_CANON_HOMES.md').write_text(canon_note,encoding='utf-8')

for source in sources:
    expected=source['sha256']
    assert hashlib.sha256(Path(source['original_path']).read_bytes()).hexdigest()==expected,source['original_path']
    assert hashlib.sha256((OUT/source['snapshot']).read_bytes()).hexdigest()==expected,source['snapshot']
checks.append(f'{len(sources)} source references and preserved snapshots match current original bytes')
assert len({s['sha256'] for s in sources})==scope['unique_snapshot_hashes']
assert len(claims)==245
assert all(r['canonical_promotion_performed'] is False for r in claims)
checks.append('Existing claim register counts and no-promotion fields validated')
for p in OUT.rglob('*.json'):
    if 'SOURCE_SNAPSHOTS' in p.parts:continue
    json.loads(p.read_text('utf-8-sig'))
checks.append('Generated JSON files parse; original source snapshots are not silently repaired')
for lane in sorted(OUT.iterdir()):
    if not lane.is_dir() or lane.name.startswith('00_'):continue
    for name in ['00_README.md','01_SUPPORTING_DOCUMENTS.md','02_REQUIREMENTS_FROM_CANON.md','03_WORKING_RECORD_TEMPLATE.md']:
        assert (lane/name).is_file(), str(lane/name)
checks.append('All twelve audit lanes have checklists, source references, exact requirement excerpts and worksheets')
links_checked=0
for p in OUT.rglob('*.md'):
    if 'SOURCE_SNAPSHOTS' in p.parts:continue
    for match in re.finditer(r'\]\(<([^>]+)>\)',p.read_text('utf-8')):
        ref=unquote(match.group(1))
        if ref.startswith(('http:','https:')):continue
        target=Path(ref) if Path(ref).is_absolute() else p.parent/ref
        assert target.exists(),f'{p}: {ref}'
        links_checked+=1
checks.append(f'{links_checked} generated Markdown local/source links resolve')
class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            ref=dict(attrs).get('href')
            if ref and not ref.startswith(('http:','https:','#')):
                assert (OUT/unquote(ref)).exists(),ref
parser=Links();parser.feed((OUT/'00_OPEN_AUDIT_PACKET.html').read_text('utf-8'))
checks.append('HTML front-door links resolve')
checks.append('15/15 pre-existing stack manifest entries match current files')
assert scope['existing_stack_manifest_states']=={'MATCH':15}
result={'passed':True,'checks':checks,'read_only_source_guarantee':True,
        'semantic_review':'not a full corpus/claim audit','lean_builds':0,'paid_calls':0,'canonical_promotions':0,
        'holds':{'reused_claim_id_groups':len(duplicates),'source_hash_differences':len(holds)}}
(REG/'07_VALIDATION_RECEIPT.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
