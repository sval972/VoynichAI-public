from pathlib import Path
import sys,urllib.parse,hashlib
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
p=load('data/metadata/LR067_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/LR067_output_freeze.json')['bindings']);check_guard('LR067_DIRECT_PUBLIC_CATALOG_DELIVERY');out=Path('results/LR067/v1');rows=load(out/'request_receipts.json');summary=load(out/'summary.json');assert 1<=len(rows)<=3 and rows[0]['url']==p['url'];previous=None
for n,row in enumerate(rows):
    assert row['request_index']==n and row['method']=='GET';parsed=urllib.parse.urlparse(row['url']);assert parsed.scheme=='https' and parsed.hostname=='south-asian.bodleian.ox.ac.uk'
    if previous is not None:assert previous['http_status'] in [301,302,303,307,308];assert row['url']==urllib.parse.urljoin(previous['url'],dict((k.lower(),v) for k,v in previous['headers'])['location'])
    if row['body_path']:
        body=Path(row['body_path']).read_bytes();assert len(body)==row['body_bytes']<=p['max_body_bytes']+1 and sha(row['body_path'])==row['body_sha256'] and row['complete_body']==(len(body)<=p['max_body_bytes'])
    previous=row
assert summary['images']==summary['views']==0 and summary['requests']==len(rows) and summary['raw_HTTP_bytes'] and summary['no_subordinate_or_script_execution'];decision=load(out/'documentary_role_decision.json');assert decision['images']==decision['views']==0 and decision['H012_native_comparison']=='UNTESTED'
if decision['status']=='READY_EXPLICIT_BODY_TEXT':
    assert summary['status']=='METADATA_RETRIEVED_REQUIRES_DOCUMENTARY_REVIEW';body=Path(decision['support_body_path']).read_bytes().decode(decision['decoding']);assert decision['support_clause'] in body;manifest=load('literature/raw/LR065/object_1_manifest.body');canvases=manifest['items'] if 'items' in manifest else manifest['sequences'][0]['canvases'];matches=[c for c in canvases if c.get('label')==decision['exact_manifest_label']];assert len(matches)==1 and (matches[0].get('id') or matches[0].get('@id'))==decision['canvas_id'];assert decision['human_reviewed_explicit_primary_text_association']
else:assert decision['status'] in ['NOT_READY_SOURCE_ACCESS','NOT_READY_NO_EXPLICIT_TEXT_LEAF'] and decision['selected_leaf'] is None and decision['canvas_id'] is None
dump(out/'independent_catalog_delivery_audit.json',dict(status='pass_direct_delivery_byte_budget_and_documentary_decision_audit',P1=True,P2=True,P3=True,P4=True,requests=len(rows),images=0,views=0,decision=decision['status'],H012_native_comparison='UNTESTED',no_network_or_image_in_auditor=True));print(dict(status='AUDITED',decision=decision['status'],requests=len(rows)))
