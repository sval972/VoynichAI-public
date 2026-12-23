from pathlib import Path
from urllib.parse import urljoin,urlparse
import sys,re,html
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
reg=load('data/metadata/LR044_scope_registration.json');verify_bindings(reg['bindings']);check_guard('LR044_guide_metadata_fetch_v1');R=Path('results/LR044/v1');receipt=load(R/'http_receipt.json');assert receipt['url']==reg['url'] and receipt['requests']==1 and receipt['redirects_followed']==receipt['image_requests']==receipt['views']==0 and receipt['body_sha256']==sha(receipt['body_path']) and receipt['body_bytes']==Path(receipt['body_path']).stat().st_size;assert load(R/'fixtures.json')==dict(tests=6,failures=0,errors=0);actual=load(R/'illustration_routes.json');images=[]
if receipt['utf8_decoded']:
    text=Path(receipt['body_path']).read_bytes().decode('utf8');scrubbed=re.sub(r'<(script|style)\b[^>]*>.*?</\1\s*>',lambda m:' '*len(m.group()),text,flags=re.S|re.I);scrubbed=re.sub(r'<!--.*?-->',lambda m:' '*len(m.group()),scrubbed,flags=re.S)
    for m in re.finditer(r'<img\b([^>]*)>',scrubbed,re.I):
        attrs={}
        for am in re.finditer(r'([\w:-]+)\s*=\s*(?:"([^"]*)"|\x27([^\x27]*)\x27|([^\s>]+))',m.group(1)):
            value=next(v for v in am.groups()[1:] if v is not None);attrs[am.group(1).lower()]=html.unescape(value)
        preceding=' '.join(html.unescape(re.sub(r'<[^>]*>',' ',scrubbed[:m.start()])).split())[-1600:];images.append(dict(image_index=len(images),attributes=attrs,preceding_text=preceding))
selected=[]
for purpose in ['minim','compression']:
    for im in images:
        src=im['attributes'].get('src','');url=urljoin(reg['url'],src);u=urlparse(url)
        if purpose in im['preceding_text'].lower() and all(s['image_index']!=im['image_index'] for s in selected) and u.scheme=='https' and u.hostname=='sites.exeter.ac.uk' and u.path.lower().endswith(('.jpg','.jpeg','.png','.webp')):selected.append(dict(purpose=purpose,url=url,**im));break
assert actual==dict(all_img_tags=images,selected=selected,source_adjacency_not_depicted_content=True);pred=dict(D1='PASS' if len(selected)==2 else 'NOT_READY',D2='PASS',D3='NOT_READY');old=load(R/'predictions.json');assert old['D1']==pred['D1'] and old['D3']==pred['D3'];dump(R/'independent_validation.json',dict(status='pass',image_tags=len(images),selected_routes=len(selected),source_bytes_status_and_request_budget_checked=True,independent_regex_attributes_text_prefixes_base_url_and_order=True,no_production_parser_import=True,final_predictions=pred,no_images_requested_or_viewed=True));print(dict(status='pass',predictions=pred,image_tags=len(images),selected_routes=len(selected)))
