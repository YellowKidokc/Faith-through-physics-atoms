"""Generate a local projection from YAML; private details require explicit review mode."""
from pathlib import Path
import argparse
import html
import json
import yaml
from validate_record import validate_record
from render_complete_block import render_block

HERE = Path(__file__).resolve().parent

def render(record, audience='public'):
    validate_record(record)
    mapping = json.loads((HERE / 'TEN_QUESTIONS_MAP.json').read_text(encoding='utf-8'))['feeds']
    titles = ['Claims','Foundations','Derivations','Sources','Formal checks','Computational tests',
              'Alternatives','Failure and boundaries','Dependencies','Contribution']
    questions = ['What exactly are you saying?', 'What do your words mean?', 'How did you get there?',
                 'Who says so, where, and what does it support?', 'What exact statement was formally checked?',
                 'Did you run it, and what happened?', 'What is the strongest other explanation?',
                 'What would fail this claim, and where does it stop applying?',
                 'What does this rest on, and what rests on it?', 'What did you add, and how sure are you?']
    draft = record['model_draft']
    paper_id = str(record['identity']['existing_paper_id'] or 'Unassigned paper')
    notice = ('Illustrative contract preview. Draft analysis only. No Lean, Z3 or Python execution is claimed. Canon remains pending.'
              if paper_id.startswith('ILLUSTRATIVE.') else
              'Working assessment. Read each recorded status and its supporting receipts. Rendering this page does not verify the paper or change its standing.')
    parts = ['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
             '<title>CHAPEL — One Record preview</title><style>body{background:#111;color:#eee;font:17px/1.6 system-ui;margin:0}main{max-width:960px;margin:auto;padding:32px 20px}details{background:#1d1d20;border:1px solid #444;padding:16px;border-radius:8px;margin:14px 0}summary{cursor:pointer;font-weight:650}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.5 monospace}a{color:#b9c8ff}.notice{border-left:4px solid #e5b75d;padding:12px}code{color:#e5b75d}</style><main>',
             '<h1>CHAPEL — Ten Questions, One Record</h1>',
             '<p class="notice">'+html.escape(notice)+'</p>',
             '<p>Paper: '+html.escape(paper_id)+'</p>',
             render_block(record,audience)]
    for i, title in enumerate(titles, 1):
        key = f'{i:02}'
        codes = mapping[key]
        if key == '01':
            claims = draft['claim_bundle']['claims']
            plain = ' '.join(c['plain_line'] for c in claims) or 'No claims extracted yet.'
            payload = draft['claim_bundle']
        else:
            payload = {code:draft['stations'][code] for code in codes}
            plain = ' '.join(draft['stations'][code]['plain_line'] for code in codes)
        parts.append('<details id="question-'+key+'"><summary>'+key+' · '+html.escape(questions[i-1])+'</summary><p><strong>'+html.escape(title)+'</strong></p><p>'+html.escape(plain)+'</p>')
        if audience == 'review':
            parts.append('<details><summary>Expand technical YAML · private review</summary><pre>'+html.escape(yaml.safe_dump(payload,sort_keys=False,allow_unicode=True))+'</pre></details>')
        else:
            parts.append('<p>Draft technical details require a reviewed public projection.</p>')
        parts.append('</details>')
    parts.append('</main></html>')
    return ''.join(parts)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('record',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--audience',choices=['public','review'],default='public')
    args = parser.parse_args()
    record = yaml.safe_load(args.record.read_text(encoding='utf-8'))
    with args.output.open('x',encoding='utf-8') as f:
        f.write(render(record,args.audience))
    print(json.dumps({'output':str(args.output),'audience':args.audience,'provider_calls':0}))
