"""Full CHAPEL YAML block for the top of a paper; no API or source HTML edits."""
from pathlib import Path
import argparse
import copy
import html
import json
import yaml
from build_expanded_master import build,dump
from validate_record import validate_record

HERE=Path(__file__).resolve().parent

def render_block(record=None,audience='public'):
    if audience not in ('public','review'):raise ValueError('Unknown audience')
    master=build()
    if record is not None:
        validate_record(record)
        if audience=='review':master['paper_record']=copy.deepcopy(record)
        else:
            master['paper_record']['identity']['existing_paper_id']=record['identity']['existing_paper_id']
            master['paper_record']['identity']['paper_version']=record['identity']['paper_version']
    master['contract']['projection']=('PRIVATE_REVIEW_ACTUAL_RECORD_AND_CATALOG' if audience=='review' else 'PUBLIC_FIELD_CATALOG_AND_UNFILLED_RECORD_SHELL')
    # Public pages can expose every field definition without exporting private
    # evidence, generated code, run commands or source text in actual records.
    label='Full CHAPEL YAML · every declared field'
    note=('Field catalog plus this paper’s recorded draft. Empty templates are examples of shape, not findings.' if audience=='review'
        else 'Complete field catalog and unfilled record shell. Paper-specific private records are excluded.')
    block_id='full-yaml' if audience=='review' else 'chapel-complete-yaml'
    return ('<section id="chapel-top-block" aria-label="CHAPEL verification record">'
        '<details id="'+block_id+'"><summary>'+label+'</summary><p>'+html.escape(note)+'</p>'
        '<p>Claims + 13 supporting stations + runner receipt · 19 claim profiles · 249 station payload fields.</p>'
        '<p>Unknown, not assessed and not applicable are distinct. A listed field is not a completed check.</p>'
        '<button type="button" id="chapel-copy-yaml">Copy complete YAML</button><span id="chapel-copy-status" role="status"></span>'
        '<pre id="chapel-yaml-text" tabindex="0">'+html.escape(dump(master))+'</pre></details></section>'
        '<script>(function(){var b=document.getElementById("chapel-copy-yaml");b.addEventListener("click",async function(){'
        'var s=document.getElementById("chapel-copy-status"),t=document.getElementById("chapel-yaml-text");'
        'try{await navigator.clipboard.writeText(t.textContent);s.textContent=" Copied.";}'
        'catch(e){var r=document.createRange();r.selectNodeContents(t);var a=window.getSelection();a.removeAllRanges();a.addRange(r);s.textContent=" Text selected; press Ctrl+C.";}});})();</script>')

def render_page(record=None,audience='review'):
    title='CHAPEL — one complete expandable YAML'
    block=render_block(record,audience)
    paper=(record or {}).get('identity',{}).get('existing_paper_id') or 'Unassigned paper / template preview'
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>'+title+'</title><style>body{margin:0;background:#111315;color:#e5e2da;font:16px/1.6 system-ui}main{max-width:1100px;margin:auto;padding:28px 20px}h1{color:#e4c16a}details{border:1px solid #6f5b31;background:#191c20;border-radius:10px;padding:18px;margin:20px 0}summary{cursor:pointer;color:#ebcb78;font-size:19px;font-weight:650}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.6 Consolas,monospace;max-height:65vh;overflow:auto;background:#101214;padding:16px}button{background:#292514;color:#f2d788;border:1px solid #9f8649;border-radius:6px;padding:10px;cursor:pointer}a{color:#9ed3ed}</style><main><h1>'+title+'</h1><p>'+html.escape(str(paper))+'</p>'
        +block+'<article id="paper-content"><h2>The paper starts here</h2><p>This is an integration preview. The expandable CHAPEL block stays above the paper. No manuscript was changed and no review or execution was fabricated.</p></article></main></html>')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path)
    p.add_argument('--record',type=Path);p.add_argument('--audience',choices=['public','review'],default='review')
    a=p.parse_args();record=yaml.safe_load(a.record.read_text(encoding='utf-8')) if a.record else None
    with a.output.open('x',encoding='utf-8') as f:f.write(render_page(record,a.audience))
    print(json.dumps({'output':str(a.output),'audience':a.audience,'provider_calls':0}))
