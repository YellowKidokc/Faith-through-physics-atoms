from pathlib import Path
import json,html
HOME=Path(__file__).resolve().parents[2]
def build():
 catalog=json.loads((HOME/'.BACKSIDE/API/RIGOR_CATALOG.json').read_text(encoding='utf-8'));e=html.escape
 body='<h1>Ten areas of rigor</h1><p>400 fields · Draft template catalog · No assessments or canon assignments</p><input id="search" aria-label="Search fields" placeholder="Find a field: ablation, uncertainty, grace, source…">'
 for c in catalog['categories']:
  pay=c['payload'];body+='<section><h2>'+e(c['name'])+'</h2><p>'+e(pay['guiding_question'])+'</p><details><summary>Assessment method and adversarial checks</summary>'
  for key,title in [('assessment_method','Method'),('adversarial_checks','Adversarial checks'),('scoped_metrics','Scoped metrics')]:body+='<h3>'+title+'</h3><ul>'+''.join('<li>'+e(x)+'</li>' for x in pay.get(key,[]))+'</ul>'
  body+='</details><details class="fields"><summary>Open 40 fields</summary>'
  for f in pay['fields']:body+='<div class="field"><small>'+e(f['field_id'])+' · '+e(f['group'])+'</small><p>'+e(f['label'])+'</p><span>NOT ASSESSED</span></div>'
  body+='</details></section>'
 page='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Rigor cards</title><style>body{background:#050505;color:#e5eaf3;font:16px/1.6 system-ui;max-width:1120px;margin:auto;padding:24px}section{border:1px solid #2a3b58;padding:20px;border-radius:8px;margin:16px 0}h1,h2,summary{color:#87b8ff}summary{cursor:pointer}.field{border-bottom:1px solid #283248;padding:12px}small,span{color:#abb8cf}input{width:95%;padding:14px;background:#111b2a;color:white;border:1px solid #5778a3}a{color:#87b8ff}</style>'+body+'''<script>document.getElementById('search').oninput=e=>{const q=e.target.value.toLowerCase();for(const s of document.querySelectorAll('section')){let n=0;for(const f of s.querySelectorAll('.field')){f.hidden=!f.textContent.toLowerCase().includes(q);if(!f.hidden)n++}s.hidden=n===0;s.querySelector('details.fields').open=!!q&&n>0}}</script></html>'''
 out=HOME/'OUTBOX/RIGOR_CARDS.html';out.write_text(page,encoding='utf-8');print(out)
if __name__=='__main__':build()
