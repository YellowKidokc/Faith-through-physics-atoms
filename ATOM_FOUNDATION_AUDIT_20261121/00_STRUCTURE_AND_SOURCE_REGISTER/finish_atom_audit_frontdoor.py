from pathlib import Path
import json
import shutil
from playwright.sync_api import sync_playwright

root=Path(r'D:\GitHub\Faith-through-physics-atoms\ATOM_FOUNDATION_AUDIT_20261121')
reg=root/'00_STRUCTURE_AND_SOURCE_REGISTER'
sources=json.loads((reg/'02_SOURCE_MANIFEST.json').read_text('utf-8'))
preview=next(s for s in sources if s['path']=='external/atom_ledger_snapshot_preview.html')
front=root/'00_OPEN_AUDIT_PACKET.html'
text=front.read_text('utf-8')
anchor='<a href="12_ATOM_CANDIDATES/05_SUBJECT_PACKET_TEMPLATE.md">One-subject case template</a>'
assert text.count(anchor)==1
text=text.replace(anchor,anchor+'<a href="'+preview['snapshot']+'">Atom snapshot example</a>')
front.write_text(text,encoding='utf-8')
guide='''# Snapshot front end and underlying records

The HTML example preserved with this packet is the paper-at-a-glance preview David reviewed.
It displays the claim, operators with input/action/output and source atoms, ORBITS, assumptions,
evidence and open gaps. Ten spiritual fields remain available on demand.

This is a UI example using historical seed data, not a current audit of the Master Equation.
The seed's statuses and receipt labels are not new verification. Keep this boundary in later renders.

The full directional ORBITS source is preserved separately in this lane's source list:
six core slots, twelve model conditions, ten spiritual fields and source/actor/receiver/response metadata.

For production, the view must project one owned source record and its typed links. Paper context,
selected claim, evidence object, proof object and process must stay distinguishable. Missing mappings
must not become zeroes or new claims. Each displayed fact needs a source/version or an explicit unknown.
'''
(root/'07_OPERATORS_AND_ORBITS/04_SNAPSHOT_RENDERING_GUIDE.md').write_text(guide,encoding='utf-8')
errors=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,channel='msedge')
    page=browser.new_page(viewport={'width':1440,'height':1080})
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(text,wait_until='load')
    assert page.locator('article').count()==12
    assert 'Working audit packet' in page.locator('.notice').inner_text()
    page.screenshot(path=str(reg/'audit_frontdoor_desktop.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.screenshot(path=str(reg/'audit_frontdoor_mobile.png'),full_page=True)
    assert not errors
    browser.close()
(reg/'08_FRONTDOOR_CHECKS.json').write_text(json.dumps({'passed':True,'cards':12,'desktop':[1440,1080],
    'mobile':[390,844],'mobile_page_overflow':False,'javascript_errors':errors},indent=2),encoding='utf-8')
for name in ['check_atom_audit_packet.py','finish_atom_audit_frontdoor.py']:
    shutil.copy2(Path(__file__).parent/name,reg/name)
print('HTML front door passed desktop and mobile rendering checks; linked snapshot example included')
