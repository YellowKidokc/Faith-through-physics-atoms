"""Preservation-first audit workbench. No source writes, engines, models or admission actions."""
from pathlib import Path
from collections import Counter, defaultdict
from datetime import datetime, timezone
import csv
import hashlib
import html
import json
import os
import re
import shutil

ROOT = Path(r'D:\GitHub\Faith-through-physics-atoms')
OUT = ROOT / 'ATOM_FOUNDATION_AUDIT_20261121'
assert not OUT.exists(), 'Output already exists: inspect before rebuilding'
NOW = datetime.now(timezone.utc).isoformat()
LANES = [
('01_CLAIMS','Claims','CLAIM','CAS', ['2. THE ATOM DEFINED','7. THE MINIMAL UNIFIED ATOM RECORD','8. WHAT IT MEANS FOR A CLAIM TO OPEN','9. COMPLETION CONDITIONS'], [
 'Preserve the exact source assertion and span; split only independently gradable assertions.',
 'State technical and plain versions, quantifiers, scope, exact negation and boundaries.',
 'Distinguish definitions, admitted roots, derived claims and bridge premises.',
 'Link applicable hypotheses, evidence, proof, tests, objections and unresolved items.',
 'Retain identity/version lineage and all source statuses without automatic promotion.']),
('02_PROOFS','Proofs','PROOF','CAS / MTH',['12. MATHEMATICS AND FORMAL METHODS','15B. THE PROOF LAYER'],[
 'Name the exact conclusion claim and the premise IDs and versions.',
 'Expose every inference license and intermediate derivation, not just a dependency arrow.',
 'Separate assumptions used in formulation from assumptions used in derivation.',
 'Bind any check/build receipt to source bytes, toolchain, command and exit status.',
 'State interpretation boundaries and preserve countermodels and weaker repaired successors.']),
('03_EVIDENCE','Evidence','EVIDENCE','RES / CAS',['15A. THE EVIDENCE LAYER'],[
 'Preserve raw source, source locator, custody and actual acquisition method.',
 'State the protocol, conditions, controls, raw record and derived artifacts.',
 'For each target claim state support, challenge or neutral bearing and its discrimination rationale.',
 'Record shared-source dependence; copied sources and repeated model answers are not independent witnesses.',
 'Keep citation authenticity, evidence bearing and the truth of a claim separate.']),
('04_HYPOTHESIS','Hypotheses','CLAIM subtype; tests are PROCESS','CAS',['7. THE MINIMAL UNIFIED ATOM RECORD','11. PHYSICS','15. OTHER REGISTERS','20. THE PRESSURE TEST'],[
 'Write the precise conditional prediction and its parent claim/dependencies.',
 'Route the burden by register; do not require a laboratory measurement for every logical or theological claim.',
 'For empirical tests define observable, units, direction/magnitude where warranted, controls and comparison baseline.',
 'Specify observation window, threshold and what would distinguish the strongest rival before running a test.',
 'Separate a proposed prediction, an executed protocol and its recorded result.']),
('05_LEAN_AND_CHECKS','Lean and formal checks','PROOF / PROCESS; source files are artifacts','MTH / RCP',['12. MATHEMATICS AND FORMAL METHODS','15B. THE PROOF LAYER'],[
 'Locate the real Lean project, imports, dependency lock and toolchain; do not relocate build-bound code.',
 'Preserve the exact theorem, types and assumption declarations.',
 'Record source hash, command, tool versions, exit status, admitted gaps and axiom dependencies for a new build.',
 'Label historical receipts as reported until replayed against their pinned sources.',
 'Do not upgrade an axiom declaration or trivial definition into a derived world/theology result.']),
('06_FALSIFICATION','Falsification and countermodels','PROCESS test; PROOF or EVIDENCE outcome','CAS / GAP',['7. THE MINIMAL UNIFIED ATOM RECORD','20. THE PRESSURE TEST','28. FAILURE PROPAGATION','29. THE CORRECTION RECORD'],[
 'Identify the exact claim/version attacked and the register-appropriate defeat condition.',
 'Keep empirical falsification, formal counterexample and criticism of an interpretation distinct.',
 'Write a discriminating protocol with controls and a stopping/decision rule; not just a request to disagree.',
 'Preserve failed attempts, negative results, countermodels and the precise scope of any repair.',
 'Propagate only through licensed dependency edges; analogy does not carry automatic falsification.']),
('07_OPERATORS_AND_ORBITS','Operators and spiritual ORBITS','PROCESS / CLAIM predicates; metadata views','ORB / MTH',['16. THE INVARIANT SIGNATURE','14. BRIDGES'],[
 'Name each operation with typed input, action, output and source span.',
 'Map Operator, Readout, Boundary, Invariant, Transition and State without inventing missing fields.',
 'Retain the twelve model-condition fields and ten spiritual/moral fields in the full template.',
 'Separate acting subject, source of capacity, recipient, object, mediator and response event.',
 'Distinguish boundary from initial conditions, God from finite receivers, and proposed correspondence from demonstrated mapping.']),
('08_DEFINITIONS_AND_DEPENDENCIES','Definitions, axioms and dependencies','CLAIM / definition; typed edges','TRM / CAS',['12.1 Definition','12.2 Axiom use','24. ATOMS CONTAIN ATOMS','25. THE THREE TERMINI','27. TYPED EDGES'],[
 'Give each term sense and symbol its exact definition and scope.',
 'Name primitive/admitted-root assumptions explicitly; retain the God-as-root theological frame without hiding added premises.',
 'Link definition, lemma and theorem dependencies by ID/version; a link alone is not an inference.',
 'Declare PRIMITIVE, INDEPENDENT_EMPIRICAL_INPUT or OPEN termini where applicable.',
 'Keep Greek/Hebrew lexical references and Scripture uses source-linked; never fill database evidence from memory.']),
('09_REVIEW_AND_OBJECTIONS','Review, objections and correction','Review records / PROCESS receipts','REV / CAS',['20. THE PRESSURE TEST','29. THE CORRECTION RECORD','40. SEMANTIC REVIEW'],[
 'Retain the strongest objection in its own scope, with source and reviewer attribution.',
 'Record what holds, what fails, the proposed repair and the test that could settle it.',
 'Keep discovery, classification, criticism, formal verification and human ruling distinguishable.',
 'Record review coverage, unread inputs and unresolved disagreements rather than implying exhaustive reading.',
 'Bind a review to an exact version; changed content requires a new review or explicit limited carry-forward.']),
('10_CANON_REVIEW','Canon review and ruling packet','Admission event; not a new atom type','CAN / REV',['34. CANDIDATE AND ADMITTED GRAPHS','35. THE RULING PACKET','41. MIGRATION CONTRACT','48. BEFORE ADMISSION'],[
 'Select exact candidate IDs/versions and the proposed action: return, weaken, amend, admit, withdraw or hold.',
 'Show the prior/current difference, supporting records, missing burdens, objections and downstream blast radius.',
 'Keep eligibility, reviewer approval and human admission separate.',
 'Require an explicit attributable human ruling with rationale and a receipt before admission.',
 'Preserve prior canonical publications and rejected/returned versions; never promote by folder name or API verdict.']),
('11_PIPELINE_AND_TEMPLATES','Pipeline, prompts and execution','PROCESS','STR / RCP',['15C. THE PROCESS LAYER','39. FORMAT VALIDATION','43. PROCEDURAL GUARDS','44. TOOL GUARDS'],[
 'Run discovery before controlled classification; pin upstream outputs by hash.',
 'Gate classification and reconciliation on their upstream completion states.',
 'Separate native statement, bridge statement and identification statement.',
 'Reuse existing schemas, validators and scripts before proposing another implementation.',
 'Record provider/model/prompt/source/output hashes, truncation, errors, usage and cost for any future call; no paid call occurs in this packet.']),
('12_ATOM_CANDIDATES','Carve-out candidates and subject packets','Candidate graph only','CAS / STR',['36. EXAMPLE A','37. EXAMPLE B','38. EXAMPLE C','41. MIGRATION CONTRACT'],[
 'Begin with one bounded subject and preserve its source before decomposing it.',
 'Create independently reviewable claim/evidence/proof/process candidates only after discovery and burden routing.',
 'Link every component back to its source and to the supporting lanes; do not copy whole papers into claims.',
 'Build the paper snapshot as a projection of the owned records, including operators, ORBITS and open gaps.',
 'Stop at candidate readiness for review; do not mint permanent addresses or select canon automatically.'])]
KEYWORDS = {
'01_CLAIMS':r'claim|capsule|atom|discovery|question',
'02_PROOFS':r'proof|deriv|formal|axiom|lean|envelope',
'03_EVIDENCE':r'evidence|source|citation|custody|bearing|coverage',
'04_HYPOTHESIS':r'hypothes|predict|truth.space|question|countermodel|discovery',
'05_LEAN_AND_CHECKS':r'lean|proof|formal|solver|z3|test_|check|toolchain|lake',
'06_FALSIFICATION':r'falsif|kill|countermodel|adversar|gauntlet|correction|truth.space',
'07_OPERATORS_AND_ORBITS':r'orbit|operator|spiritual|invariant|bridge|mapping|grammar',
'08_DEFINITIONS_AND_DEPENDENCIES':r'definition|lexicon|axiom|vocab|dependenc|language|termin',
'09_REVIEW_AND_OBJECTIONS':r'review|audit|objection|correction|adversar|conflict',
'10_CANON_REVIEW':r'canon|admission|publication|gate|ratification|ruling',
'11_PIPELINE_AND_TEMPLATES':r'pipeline|prompt|template|schema|contract|grammar|run_|service|implementation|registry|api',
'12_ATOM_CANDIDATES':r'candidate|claim|capsule|atom|intake|snapshot|pill|shell'
}
SKIP={'.git','node_modules','.venv','venv','__pycache__','.pytest_cache','.lake','dist','build',OUT.name}
PRIVATE=re.compile(r'(^|[._-])(keys?|secrets?|credentials?|tokens?|passwords?)([._-]|$)|^\.env', re.I)
TEXT={'.md','.txt','.json','.jsonld','.yaml','.yml','.sql','.py','.lean','.html','.css','.js','.toml','.csv'}
SUPPORT_ROOTS={'_final_api_calls','_docs','_schema','_template','_protocol','_vocab','_definitions','_information_object_standard','schemas','docs','tests','_scripts','canon_guard_v0.1.0','claim-atom-standard-1.0'}
errors=[]; exclusions=Counter(); inventory=[]; chosen=[]
for base,dirs,files in os.walk(ROOT, onerror=lambda e: errors.append(str(e))):
    kept=[]
    for d in dirs:
        p=Path(base)/d
        if d in SKIP or (hasattr(p,'is_junction') and p.is_junction()) or p.is_symlink():
            exclusions[d]+=1
        else: kept.append(d)
    dirs[:]=kept
    for name in sorted(files):
        p=Path(base)/name; rel=p.relative_to(ROOT)
        if PRIVATE.search(name): exclusions['private-name files']+=1; continue
        try: size=p.stat().st_size
        except OSError as exc: errors.append(str(exc)); continue
        item={'path':rel.as_posix(),'bytes':size,'extension':p.suffix.lower(), 'scope':'metadata inventory only'}
        inventory.append(item)
        parts=rel.parts
        support = (parts[0] in SUPPORT_ROOTS or (len(parts)==1 and p.suffix.lower()=='.md')
                   or parts[:2]==('_BEST_ATOMS','claims') or (parts[0]=='lean' and '.lake' not in parts))
        if support and p.suffix.lower() in TEXT and size<=3_000_000:
            chosen.append((p,rel.as_posix(),'repository_support_or_source'))

external=[
(Path(r'\\192.168.2.50\h_hp\Obsidian\Axiom\01_AXIOM_SANDBOX\08_DIRECTIONAL_ORBITS_TEMPLATE_DRAFT.md'),'external/08_DIRECTIONAL_ORBITS_TEMPLATE_DRAFT.md'),
(Path(r'\\192.168.2.50\h_hp\Obsidian\Axiom\01_AXIOM_SANDBOX\07_DIRECTIONAL_ORBITS_DEEPSEEK_REVIEW.md'),'external/07_DIRECTIONAL_ORBITS_DEEPSEEK_REVIEW.md'),
(Path(r'\\192.168.2.50\h_hp\Desktop\KIMI_corpus_report_2026-09-27\C_P_E_L\atom_ledger_snapshot_preview.html'),'external/atom_ledger_snapshot_preview.html')]
for p,label in external:
    if p.is_file(): chosen.append((p,label,'external_reference'))
    else: errors.append('External reference unavailable: '+str(p))

OUT.mkdir(); reg=OUT/'00_STRUCTURE_AND_SOURCE_REGISTER'; reg.mkdir(); snaps=reg/'SOURCE_SNAPSHOTS'; snaps.mkdir()
def write(path,text): path.write_text(text,encoding='utf-8')
def dump(path,data): write(path,json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def table(path,rows,fields):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def link(label,path): return '['+label.replace('[','(').replace(']',')')+'](<'+path.replace('\\','/')+'>)'

sources=[]; by_path={}; bytes_by_hash={}
for p,relative,kind in sorted(chosen,key=lambda x:x[1].casefold()):
    try: data=p.read_bytes()
    except OSError as exc: errors.append(str(exc));continue
    digest=hashlib.sha256(data).hexdigest()
    if digest not in bytes_by_hash:
        snap=snaps/(digest+p.suffix.lower());snap.write_bytes(data);bytes_by_hash[digest]=snap
    snap=bytes_by_hash[digest]
    decoded=data.decode('utf-8-sig',errors='replace') if p.suffix.lower() in TEXT else ''
    headings=re.findall(r'^#{1,4}\s+(.+)$',decoded,re.M)
    name_context=relative+' '+ ' '.join(headings[:18])
    lanes=[key for key,_,_,_,_,_ in LANES if re.search(KEYWORDS[key],name_context,re.I)]
    if relative.startswith('_final_api_calls/'):
        lanes=list(dict.fromkeys(lanes+['11_PIPELINE_AND_TEMPLATES']))
    record={'source_id':f'SRC{len(sources)+1:05d}','path':relative,'original_path':str(p),'sha256':digest,
            'bytes':len(data),'snapshot':snap.relative_to(OUT).as_posix(),'kind':kind,
            'lane_proposals':lanes,'assignment_basis':'filename and first 18 headings; organizational proposal only',
            'content_review':'preserved and indexed; not a claim-by-claim semantic review',
            'title':headings[0] if headings else p.name}
    sources.append(record); by_path[relative]=record

table(reg/'01_REPOSITORY_INVENTORY.csv',inventory,['path','bytes','extension','scope'])
dump(reg/'02_SOURCE_MANIFEST.json',sources)
table(reg/'02_SOURCE_MANIFEST.csv', [{**s,'lane_proposals':' | '.join(s['lane_proposals'])} for s in sources],
      ['source_id','path','original_path','sha256','bytes','snapshot','kind','lane_proposals','assignment_basis','content_review'])
canon_path='_final_api_calls/03_THE_CLAIM_ATOM_EXPANSION_CANON_v1_1_FOUR_OBJECT_LAYERS_FULL.md'
canon=(ROOT/canon_path).read_text('utf-8-sig').splitlines()
def excerpt(prefix):
    start=next((i for i,l in enumerate(canon) if re.match(r'^#{1,4} ',l) and l.lstrip('# ').startswith(prefix)),None)
    if start is None:return None
    level=len(canon[start])-len(canon[start].lstrip('#'))
    end=next((i for i in range(start+1,len(canon)) if re.match(r'^#{1,4} ',canon[i]) and len(canon[i])-len(canon[i].lstrip('#'))<=level),len(canon))
    return start+1,end,'\n'.join(canon[start:end])

for folder,title,obj,role,sections,checks in LANES:
    dest=OUT/folder;dest.mkdir()
    lane_sources=[s for s in sources if folder in s['lane_proposals']]
    readme=f'''---
title: "{title} — audit lane"
record_type: audit_lane
status: WORKING_REVIEW_PACKET
canon_admission: false
created_by: Codex
---

# {title}

This is an audit and navigation lane, not a new primary atom type or a replacement series taxonomy.

**Object relationship:** {obj}. **21-role crosswalk:** {role}.

{link('Return to the packet','../00_START_HERE.md')} · {link('Supporting documents','01_SUPPORTING_DOCUMENTS.md')} · {link('Exact requirements extracted from the source','02_REQUIREMENTS_FROM_CANON.md')} · {link('Working record template','03_WORKING_RECORD_TEMPLATE.md')}

## Audit checklist

'''+ '\n'.join('- [ ] '+x for x in checks)+'''

An unchecked box means not yet assessed. It is not a finding that the claim is false or its source missing.
Folders can collect links to the same owned source without copying that source into every lane.
Existing IDs, grades, histories and source authorship remain untouched.
'''
    write(dest/'00_README.md',readme)
    doc='# Supporting documents and source artifacts\n\nAssignments below are retrieval proposals, not semantic rulings. Sources are preserved once in the central register.\n\n'
    for s in lane_sources:
        doc+=f"- **{s['source_id']}** {link(s['path'],s['original_path'])} · {link('pinned copy','../'+s['snapshot'])} · SHA-256 `{s['sha256']}`\n"
    write(dest/'01_SUPPORTING_DOCUMENTS.md',doc)
    ex=f"# Exact supporting requirements — {title}\n\nSource: `{canon_path}`. SHA-256 `{by_path[canon_path]['sha256']}`. These are preserved excerpts; their presence makes no admission ruling.\n\n"
    for section in sections:
        chunk=excerpt(section)
        if chunk:
            first,last,text=chunk;ex+=f'\n---\n\nSource lines {first}–{last}.\n\n'+text+'\n'
        else:ex+=f'\nOPEN: section heading not located: {section}\n'
    write(dest/'02_REQUIREMENTS_FROM_CANON.md',ex)
    template=f'''# {title} — working audit record

This is an unfilled review worksheet, not an atom conforming to the universal schema. Use the preserved v1.1 intake template when creating an actual atom candidate. No permanent ID is assigned here.

```yaml
packet_item_id: null
lane: {folder}
target_record_id: null
target_version: null
target_source_sha256: null
source_span: null
applicability: unknown
review_state: not_assessed
canon_admission: false
source_ids: []
source_stated_status: null
checks_actually_performed: []
reported_historical_checks: []
observations: []
missing_information: []
proposed_repairs: []
reviewed_by: null
reviewed_at: null
```

## Questions to answer

'''+ '\n'.join(f'{i+1}. {x}' for i,x in enumerate(checks))+'''

## Scope and next step

What was inspected? What remains unread or untested? Which exact source/version would settle the next issue?

Attribution is required for substantive extraction, criticism, derivation and rulings. Routine file operations belong in the packet receipt rather than being presented as intellectual authorship.
'''
    write(dest/'03_WORKING_RECORD_TEMPLATE.md',template)

# Document generations and gaps are observations, not automatic migrations.
conflicts=[
('D01','Older stage-based claim identity','_docs/CLAIM_ATOM_NODE_TYPES.md','Only 01_canonical produces claims, versus v1.1 candidate CLAIM objects before admission.','Preserve source vocabulary; map explicitly. Do not promote by folder.'),
('D02','Intake source pointer is stale','_template/CLAIM_ATOM_EXPANSION_AI_INTAKE_TEMPLATE_v1_1.md','canon_reference names the missing __1_Version_Last_Version expansion file.','The pinned _final_api_calls v1.1 file is available; propose a pointer correction separately.'),
('D03','Proof-class vocabulary differs','_template/CLAIM_ATOM_EXPANSION_AI_INTAKE_TEMPLATE_v1_1.md','Intake includes DEFINITION/AXIOM/THEOREM labels; universal schema proof_class uses build/warrant states.','Separate logical kind, register, build state and source legacy label; resolve before import.'),
('D04','Failure propagation wording differs','_template/06_falsification/README.md','Old checklist says propagation to all dependents; v1.1 requires typed licensed edges.','Use explicit dependency/bridge propagation permissions, not blanket analogy propagation.'),
('D05','Address block formatting defect',canon_path,'The code block opened at line 65 is not closed before Part II at line 70; line 68 is an isolated I.','Preserve the source; review a minimal formatting repair before treating its rendered hierarchy as reliable.'),
('D06','Folder and grade names are not rulings','README_AI_START_HERE.md','More than one layout, schema, grading vocabulary and record generation is present.','Keep aliases and histories; no silent re-ID, merge, status conversion or admission.'),
('D07','Existing Lean source needs exact scope','lean/Theophysics/A1Existence.lean','Domain and inhabited_domain are declared axioms. NothingExists is defined as every proposition being false; something_exists exhibits True.','Do not report this file as a derivation of God or nonemptiness of an arbitrary physical domain. No fresh Lean build is claimed.')]
table(reg/'03_CONFLICTS_AND_OPEN_ITEMS.csv',[dict(zip(['id','issue','source','observation','next_step'],r)) for r in conflicts],['id','issue','source','observation','next_step'])
write(reg/'03_CONFLICTS_AND_OPEN_ITEMS.md','# Conflicts and open items\n\nThese are packet-review observations, not a replacement canon.\n\n'+'\n\n'.join(f'## {a} — {b}\n\nSource: `{c}`.\n\n{d}\n\nNext: {e}' for a,b,c,d,e in conflicts))

manifest_check=[]
mf=ROOT/'_final_api_calls'/'STACK_MANIFEST_SHA256.csv'
if mf.exists():
    for row in csv.DictReader(mf.read_text('utf-8-sig').splitlines()):
        p=mf.parent/row['path'];actual=hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
        manifest_check.append({'path':row['path'],'declared_sha256':row['sha256'],'current_sha256':actual,'state':'MATCH' if actual==row['sha256'].lower() else ('MISSING' if actual is None else 'DIFFERENT')})
table(reg/'04_EXISTING_STACK_MANIFEST_CHECK.csv',manifest_check,['path','declared_sha256','current_sha256','state'])

claim_rows=[]; duplicate_ids=defaultdict(list)
for p in sorted((ROOT/'_BEST_ATOMS'/'claims').glob('*.json')):
    relative=p.relative_to(ROOT).as_posix()
    try: j=json.loads(p.read_text('utf-8-sig'))
    except (ValueError,OSError) as exc:errors.append(str(exc));continue
    beacon=j.get('beacon',{});original=beacon.get('original_atom',{});source_ref=original.get('path')
    actual=None;match='UNSPECIFIED'
    if source_ref:
        candidate=ROOT/source_ref
        if candidate.is_file():
            actual=hashlib.sha256(candidate.read_bytes()).hexdigest();match='MATCH' if actual==str(original.get('sha256','')).removeprefix('sha256:') else 'DIFFERENT'
        else:match='MISSING_AT_DECLARED_PATH'
    record={'path':relative,'record_id':j.get('id'),'claim_id':j.get('claim_id'),'node_id':j.get('node_id'),
            'claim_text':j.get('claim_text'),'source_review_status':j.get('review_status'),
            'source_verification_status':j.get('source_verification_status'),
            'defense_class':j.get('defense_class'),'source_evidence_present_count':len(j.get('evidence_present',[])),
            'source_kill_condition':j.get('kill_condition',{}).get('text'),
            'declared_original_path':source_ref,'original_hash_check':match,
            'content_review':'NOT_ASSESSED','canonical_promotion_performed':False}
    claim_rows.append(record)
    if record['claim_id']:duplicate_ids[record['claim_id']].append(relative)
table(OUT/'01_CLAIMS'/'04_EXISTING_CLAIM_REGISTER.csv',claim_rows,list(claim_rows[0]) if claim_rows else ['path'])
dump(OUT/'01_CLAIMS'/'04_EXISTING_CLAIM_REGISTER.json',claim_rows)
dump(OUT/'01_CLAIMS'/'05_DUPLICATE_DECLARED_CLAIM_IDS.json',{k:v for k,v in duplicate_ids.items() if len(v)>1})

pilots=[('74facd11cd00b64b7362.json','Existence / first-bit bundle'),('1d8ef09a17dda52b4129.json','Observer / distinction definition'),('5fdaaa5df9dd9c456b52.json','Observer plus existence / information')]
pilot_rows=[]
for filename,title in pilots:
    rel='_BEST_ATOMS/claims/'+filename
    found=next((r for r in claim_rows if r['path']==rel),None)
    if not found:continue
    s=by_path[rel];key=filename[:-5]
    pilot_rows.append({'working_key':key,'title':title,'source_claim_id':found['claim_id'],'source_id':s['source_id'],'source_sha256':s['sha256'],'state':'DISCOVERY_NOT_RUN','new_atom_id':None})
    body=f'''# Pilot intake — {title}

**Existing source claim ID:** `{found['claim_id']}`. **Source status:** `{found['source_review_status']}`.
**Packet state:** DISCOVERY_NOT_RUN. This is a review intake, not a new atom or canon selection.

{link('Original record',s['original_path'])} · {link('Pinned record','../'+s['snapshot'])} · `{s['source_id']}` · SHA-256 `{s['sha256']}`.

## Exact source claim

> {found['claim_text']}

## What is already reported

- Source verification label: `{found['source_verification_status']}` (preserved, not upgraded).
- Evidence-present list length in the record: {found['source_evidence_present_count']}. This is not an audit of the whole repository.
- Source-stated kill condition: {found['source_kill_condition'] or 'Not supplied in this record.'}
- Declared original-atom hash check: `{found['original_hash_check']}`. Byte agreement is provenance, not proof.

## Route through the supporting work

1. Claims: isolate the independently gradable assertions and their exact negations.
2. Definitions: separate existence, a distinction, information and observer senses; identify added encoding/interpretation premises.
3. Hypothesis: write a conditional consequence appropriate to the claim's register.
4. Evidence: identify what actually bears on each assertion and which sources share ancestry.
5. Proof / Lean: attach an exact conclusion and premises only after checking that they match. `A1Existence.lean` is a scope-review lead, not a linked proof of this claim.
6. Falsification: replace a broad challenge with a discriminating test or an explicit applicability limit.
7. ORBITS: record operations, readout, boundaries, invariants, transitions and states; unknown stays unknown.
8. Review: retain the strongest objection, disagreement and next settling test.
9. Canon review: submit exact candidate versions only after the above work; no admission has occurred here.

## Paper snapshot fields to generate later

Main claim · operators · ORBITS strip · assumptions · evidence/checks · strongest objection · open gap/defeat condition · source/edition · review state.

## Decision needed

Confirm this bounded subject, then run protected discovery before selecting new component types or permanent addresses. No APIs or source-executed checks were run to create this intake.
'''
    write(OUT/'12_ATOM_CANDIDATES'/('PILOT_'+key+'.md'),body)
dump(OUT/'12_ATOM_CANDIDATES'/'04_PILOT_QUEUE.json',pilot_rows)

write(OUT/'12_ATOM_CANDIDATES'/'05_SUBJECT_PACKET_TEMPLATE.md','''# One subject — complete linked case

Working packet key: unassigned. Source/version/hash: OPEN. Review state: NOT_ASSESSED.

| Component | Owned record/version | Exact relation | Evidence/receipt | Open burden |
|---|---|---|---|---|
| Claim | OPEN | asserts | OPEN | truth conditions and exact negation |
| Hypothesis | OPEN | conditional consequence of claim | not run | register-appropriate prediction |
| Definition / axiom / lemma | OPEN | depends_on / derivedFrom | OPEN | admitted versus derived |
| Evidence | OPEN | supports / challenges | OPEN | discrimination and independence |
| Proof | OPEN | proves exact conclusion | not built | full premise and assumption register |
| Lean artifact | OPEN | formalizes / checked_by | not run | project, imports, source, toolchain |
| Falsification protocol | OPEN | tests version | not run | countermodel / defeat threshold |
| Operator / ORBITS | OPEN | describes mechanism | OPEN | input/action/output and six slots |
| Review / objection | OPEN | challenges / reviews | not reviewed | strongest rival and repair |
| Story / public form | OPEN | renders | not reviewed | no additional factual strength |
| Human ruling | none | admits / returns / weakens | none | explicit human decision |

Folders hold the supporting case. Shared sources and definitions are linked once. Only the owned records supply generated HTML/Markdown snapshots. This worksheet does not mint permanent atom IDs.
''')

write(OUT/'10_CANON_REVIEW'/'04_RULING_PACKET_TEMPLATE.md','''# Human ruling packet — pending

SELECT: exact candidate IDs, versions and hashes.

ACT: proposed action and reason; review approval is separate from admission.

STAGE: links to isolated proposed changes; existing admitted records remain intact.

PREVIEW: exact claim and prior/current diff; definitions and dependencies; evidence and independence; proof and assumptions; hypotheses; defeat conditions and countermodels; ORBITS; strongest objection; missing work; downstream impact.

APPROVE / RETURN / HOLD: named human actor, timestamp, rationale and scope. No selection made.

Admission event: NONE. Candidate graph only. Do not run `--accept-canon` as part of assembling or reviewing this packet.
''')

# All source snapshots must still agree with the original at completion.
verify=[]
for s in sources:
    p=Path(s['original_path']);snap=OUT/s['snapshot']
    current=hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
    verify.append({'source_id':s['source_id'],'source_unchanged':current==s['sha256'],
                   'snapshot_matches':hashlib.sha256(snap.read_bytes()).hexdigest()==s['sha256']})
dump(reg/'05_SOURCE_PRESERVATION_CHECK.json',verify)
summary={'created_utc':NOW,'created_by':'Codex','request':'Assemble the complete supporting audit structure before carving atoms',
 'inventory_files':len(inventory),'preserved_source_references':len(sources),'unique_snapshot_hashes':len(bytes_by_hash),
 'lane_count':len(LANES),'claim_records_indexed':len(claim_rows),'pilot_intakes':len(pilot_rows),
 'duplicate_claim_id_groups':sum(len(v)>1 for v in duplicate_ids.values()),
 'original_atom_hash_states':dict(Counter(r['original_hash_check'] for r in claim_rows)),
 'existing_stack_manifest_states':dict(Counter(r['state'] for r in manifest_check)),
 'all_preserved_sources_unchanged':all(r['source_unchanged'] for r in verify),
 'all_snapshot_hashes_match':all(r['snapshot_matches'] for r in verify),
 'exclusions':dict(exclusions),'inventory_errors':errors,
 'semantic_review_scope':'Selected governing documents, templates, gate contracts and Lean example inspected; support assignments are proposed from names/headings; existing claim contents remain unassessed.',
 'source_writes':0,'source_moves':0,'renames':0,'paid_calls':0,'formal_checks_executed':0,'canonical_promotions':0,
 'code_executed':'This packet-builder and its integrity checker only; no recovered program, pipeline, model, Lean, solver or API was executed.'}
dump(reg/'06_BUILD_RECEIPT.json',summary)

start=f'''---
title: "Atoms — supporting case and audit workbench"
record_type: audit_packet
status: WORKING_REVIEW_PACKET
canon_admission: false
created_by: Codex
created_at: {NOW}
---

# Atoms — the complete supporting case

**Start here:** {link('Visual front door','00_OPEN_AUDIT_PACKET.html')}. This workbench gathers the specifications, templates, existing claim register and source trail needed to make complete linked atoms. It is not a new canon or a replacement classification system.

## What is in the packet

- {len(inventory):,} repository files inventoried after documented exclusions.
- {len(sources):,} supporting/source references preserved as {len(bytes_by_hash):,} unique SHA-256-pinned snapshots.
- {len(claim_rows):,} existing claim-evidence records indexed with their source statuses retained.
- {len(pilot_rows)} bounded axiom-related pilot intakes, with discovery not yet run.
- The three-call pipeline, four-object canon, hypothesis/falsification templates, schemas, gates, ORBITS extension and snapshot UI are linked and preserved.

## The folder anatomy

| Folder | Purpose | Object relationship | Existing role crosswalk |
|---|---|---|---|
'''+ '\n'.join(f'| {link(folder,folder+"/00_README.md")} | {title} | {obj} | {role} |' for folder,title,obj,role,_,_ in LANES)+f'''

## One system, several useful views

The four primary objects remain **CLAIM, EVIDENCE, PROOF and PROCESS**. Hypotheses are conditional claim candidates; test procedures are processes; Lean files and build receipts support formal proof records. Operators can be recorded as processes or predicates in the appropriate source anatomy. Canon is an admission state reached by a separate human ruling.

These folders are audit lanes with a crosswalk to the 21 workspace roles. They do not add twelve mandatory folders to every series or undo CAS consolidation. One subject's case links to the relevant lanes. The same source is stored once in this packet and referenced from every applicable lane.

## Route from supporting work to atoms

1. Preserve the source and its exact span, author and hash.
2. Run label-blind discovery; keep implied premises and open questions visible.
3. Classify and route the burden only after discovery completion.
4. Open the native claim/evidence/proof/process anatomy and supporting definitions, hypotheses, countermodels, operations and reviews.
5. Check exact sources, evidence independence and proof/interpretation boundaries.
6. Reconcile with existing identities; do not silently rename, merge or overwrite versions.
7. Generate the paper snapshot and atom views from those owned records.
8. Submit a ruling packet. Human admission is a separate action; this packet performs none.

The God-as-root theological frame is retained as an admitted starting premise where the source uses it. Additional claims, created-agency premises, lexical meanings, formal derivations and cross-domain bridges remain separately inspectable.

## Read these first

'''+ '\n'.join('- '+link(by_path[p]['title'],by_path[p]['original_path'])+' · '+link('pinned copy',by_path[p]['snapshot']) for p in [
'_final_api_calls/00_THE_THREE_CALL_CLAIM_PIPELINE_IMPLEMENTATION_v1_0.md',canon_path,
'_template/CLAIM_ATOM_EXPANSION_AI_INTAKE_TEMPLATE_v1_1.md','_docs/ADVERSARIAL_REVIEW_GATE.md','_docs/CANONICAL_PUBLICATION_GATE.md'] if p in by_path)+f'''

## Existing conflicts are visible

{link('Conflicts and open items','00_STRUCTURE_AND_SOURCE_REGISTER/03_CONFLICTS_AND_OPEN_ITEMS.md')} records the stage-era claim vocabulary, stale intake source pointer, proof-class mismatch, failure-propagation wording, address-block formatting and the scope of the existing existence Lean file. No original was silently repaired.

The prior stack-manifest check is a comparison with an older manifest, not a freshness/canon verdict. Current states: `{summary['existing_stack_manifest_states']}`.

## What is actually verified

Selected source files and their preserved copies were byte-hashed; source preservation is `{summary['all_preserved_sources_unchanged']}` and snapshot agreement is `{summary['all_snapshot_hashes_match']}`. The existing claim register's declared source paths/hashes were checked where supplied. No full argument review, new Lean/Z3 build, model response, empirical test, migration or admission is implied.

Support assignments use filenames and the first eighteen headings for retrieval. They are proposals and can place one document in several lanes. Every source's index records that limit. Runtime/vendor/cache/private material is not copied as supporting doctrine. See the {link('full build receipt','00_STRUCTURE_AND_SOURCE_REGISTER/06_BUILD_RECEIPT.json')} for inventory exclusions and errors.

## Next bounded step

Open `12_ATOM_CANDIDATES/04_PILOT_QUEUE.json`, choose one source subject, and complete its linked case. The three supplied intakes cover existence/first-bit, observer/distinction and observer/existence/information. They preserve existing IDs and `REVIEW_REQUIRED` standing. They do not select a final axiom edition or equate node numbers across editions.

## Attribution

David requested the supporting-case workbench and supplied the governing documents. Codex assembled the inventory, proposed audit lanes, wrote worksheets and review observations, and verified source hashes. Existing authorship and AI attribution remain inside the untouched source snapshots. Routine collection operations are recorded in the build receipt.
'''
write(OUT/'00_START_HERE.md',start)
write(reg/'00_SCOPE_AND_METHOD.md',f'''# Scope and method

Repository: `{ROOT}`. Date: `{NOW}`.

Inventory is recursive metadata enumeration, not a full semantic read. Sources selected for pinned preservation come from current docs, schemas, prompts, templates, scripts/tests, the Lean project and the existing `_BEST_ATOMS/claims` record generation. Other content is retained in the original repository and listed in the inventory. Vendor, runtime and caches are not elevated to governing support because they exist.

Private-name files are excluded. Skipped directories: `{dict(exclusions)}`. Enumeration/read errors: `{errors}`.

The packet does not choose an authoritative record generation, execute any recovered program or test, repair originals, mint permanent IDs, write database state, call models, or promote canon. Review coverage is explicit in the source index and build receipt. Checks are file/schema integrity and source preservation only.
''')

cards=''.join(f'<article><h2>{html.escape(title)}</h2><p>{html.escape(obj)}</p><p class="mut">Role view: {html.escape(role)} · {sum(folder in s["lane_proposals"] for s in sources)} source references</p><a href="{folder}/00_README.md">Open lane</a> <a href="{folder}/01_SUPPORTING_DOCUMENTS.md">Supporting documents</a><ul>'+''.join('<li>'+html.escape(c)+'</li>' for c in checks[:2])+'</ul></article>' for folder,title,obj,role,_,checks in LANES)
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Atoms — supporting case and audit</title><style>
*{box-sizing:border-box}body{margin:0;background:#0c1420;color:#e6edf6;font:16px/1.6 system-ui,sans-serif}main{max-width:1220px;margin:auto;padding:32px 22px}h1{font-size:32px;line-height:1.2}h2{font-size:19px;margin:0 0 8px}a{color:#8dd6ff;margin-right:14px}header p{max-width:900px}.eyebrow{color:#e4b65f;text-transform:uppercase;letter-spacing:.12em;font-size:12px}.notice{border-left:3px solid #e4b65f;padding:12px 18px;background:#182333;margin:22px 0}.stats{display:flex;gap:12px;flex-wrap:wrap;margin:24px 0}.stat{border:1px solid #34485f;border-radius:10px;padding:12px 18px}.stat strong{display:block;font-size:27px;color:#8dd6ff}.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}article{padding:22px;background:#141f2e;border:1px solid #30425a;border-radius:12px}article p{margin:7px 0}.mut,li{color:#b6c6db;font-size:13px}ul{padding-left:18px}.route{padding:20px;border:1px solid #30425a;border-radius:12px;margin:24px 0}footer{margin:28px 0;color:#b6c6db}a:focus-visible{outline:2px solid #e4b65f;outline-offset:4px}@media(max-width:850px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:520px){.grid{grid-template-columns:1fr}h1{font-size:27px}main{padding:22px 15px}}
</style><main><header><div class="eyebrow">Atoms · complete supporting case</div><h1>Make every load-bearing move inspectable.</h1><p>Gather claims, hypotheses, evidence, proofs, formal checks and countermodels into one linked case. Then carve independently reviewable atoms from the source.</p></header><div class="notice"><strong>Working audit packet.</strong> Existing sources and statuses are preserved. No new proof run, paid call or canonical admission was performed.</div>'''
page+=f'<div class="stats"><div class="stat"><strong>{len(inventory):,}</strong>files inventoried</div><div class="stat"><strong>{len(sources):,}</strong>pinned source references</div><div class="stat"><strong>{len(claim_rows):,}</strong>existing claim records indexed</div><div class="stat"><strong>{len(pilot_rows)}</strong>pilot intakes · not yet run</div></div>'
page+='<nav><a href="00_START_HERE.md">Start here</a><a href="00_STRUCTURE_AND_SOURCE_REGISTER/03_CONFLICTS_AND_OPEN_ITEMS.md">Conflicts and gaps</a><a href="00_STRUCTURE_AND_SOURCE_REGISTER/02_SOURCE_MANIFEST.csv">Source register</a><a href="12_ATOM_CANDIDATES/05_SUBJECT_PACKET_TEMPLATE.md">One-subject case template</a></nav><div class="route"><strong>Preserve → discover → classify → open the supporting case → test → reconcile → review → human ruling.</strong><br>Four primary objects: CLAIM · EVIDENCE · PROOF · PROCESS. The folders below are audit views. They do not replace the 21 workspace roles.</div><div class="grid">'+cards+'</div><footer>David supplied the direction and governing material. Codex assembled this packet on November 21, 2026. Sources are preserved once by SHA-256 and linked across lanes. Retrieval assignments are proposals; indexed does not mean semantically reviewed.</footer></main></html>'
write(OUT/'00_OPEN_AUDIT_PACKET.html',page)
shutil.copy2(Path(__file__),reg/'build_packet.py')
print(json.dumps(summary,indent=2))
