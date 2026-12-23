from pathlib import Path
from hashlib import sha256
from html import unescape
from urllib.parse import urljoin
import sys,re,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/LR087_preregistration.json')['bindings']);verify_bindings(load('data/metadata/LR087_audit_freeze.json')['bindings']);check_guard('LR087_SCHOLARLY_STATIC_HTML')
assert Path('tools/acquire_LR087_scholarly_html.py').read_bytes().replace(b'LR087',b'LR086')==Path('tools/acquire_LR086_scholarly_html.py').read_bytes()
root=Path('data/raw/external_herbals/LR087_MediManus');r=json.loads((root/'receipt.json').read_bytes());b=(root/'body.bin').read_bytes()
assert r['attempt']==1 and r['complete'] and r['status']==200 and r['mime']=='text/html' and r['requested_url']==r['resolved_url']
assert len(b)==r['bytes']==130591 and sha256(b).hexdigest()==r['sha256'] and len(b)<=5*1024*1024
text=b.decode('utf8');stripped=re.sub(r'<(script|style)\b[^>]*>.*?</\1\s*>','',text,flags=re.I|re.S)
assert not re.search(r'<base\b',stripped,re.I)
rows=[]
for attrs,inner in re.findall(r'<a\b([^>]*)>(.*?)</a\s*>',stripped,re.I|re.S):
    matches=re.findall(r'''\bhref\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))''',attrs,re.I)
    assert len(matches)<=1
    href=unescape(next((s for s in matches[0] if s),'')) if matches else None
    label=' '.join(unescape(re.sub(r'<[^>]*>','',inner)).split())
    rows.append((label,urljoin(r['resolved_url'],href) if href else None))
a=load('results/LR087/v1/all_static_anchors.json');s=load('results/LR087/v1/selected_documentary_links.json')
assert a['parsed'] and a['base_elements']==[] and len(rows)==len(a['anchors'])==101
assert rows==[(x['text'],x['resolved_href']) for x in a['anchors']]
selected=[(label,url) for label,url in rows if label in ('f. 05r','Bibliothèque nationale de France, graecus 2180')]
assert selected==[(x['text'],x['resolved_href']) for x in s['selected']] and len(selected)==3
folios=[url for label,url in selected if label=='f. 05r'];assert len(folios)==2 and len(set(folios))==1
assert folios[0]=='https://gallica.bnf.fr/view3if/ga/ark:/12148/btv1b52509195s/f15'
assert a['document_has_selected_greek'] and s['images_requested']==0 and not s['image_endpoint_verified'] and not s['rights_verified']
dump(Path('results/LR087/retention_validation.json'),dict(all_complete=True,requests=1,http200=1,raw_bytes=len(b),all_anchors_independently_reproduced=len(rows),selected_anchors=3,distinct_selected_targets=2,folio_target=folios[0],base_elements=0,body_hash_verified=True,clone_changes_only_artifact_ids=True,images=0,rights_or_image_endpoint_verified=False,scope_closed=True))
print(dict(all_complete=True,raw_bytes=len(b),anchors=len(rows),selected=3,folio_links_agree=True,image_endpoint_verified=False))
