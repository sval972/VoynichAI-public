"""Verify fixed identity-record lineage; no claim to certify visual readings."""
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import hashlib,json
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text(encoding='utf-8'))
checked={}
for name in ['E755_preregistration.json','E755_code_freeze.json','E755_visual_freeze.json']:
    for p,h in load('data/metadata/'+name)['bindings'].items():assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p;checked[p]=h
receipt=load('results/E755/v1/acquisition_receipt.json');a=load('results/E755/v1/acquisition_audit.json')
assert a['qualified'] and a['pagecount']==41 and a['independent_parsers_agree']
assert receipt['bytes']==3956716 and receipt['GETs']==1 and receipt['qualified']
source=(root/receipt['body_path']).read_bytes();assert hashlib.sha256(source).hexdigest()==receipt['sha256']==a['source_sha256']
assert source.startswith(b'%PDF-') and b'%%EOF' in source[-2048:]
obs=load('results/E755/v1/visual_observations.json');render=load('results/E755/v1/render_freeze.json')
assert obs['source_sha256']==a['source_sha256']==render['source_sha256']
assert [v['pdf_page'] for v in obs['views']]==[1,2] and sum(v['views'] for v in obs['views'])==2
assert set(render['files'])==set(v['path'] for v in obs['views'])
assert render['command'][1:8]==['-f','1','-l','2','-r','144','-png'] and render['returncode']==0
for v in obs['views']:
    assert hashlib.sha256((root/v['path']).read_bytes()).hexdigest()==render['files'][v['path']]['sha256']
    with Image.open(root/v['path']) as im:assert list(im.size)==v['original_pixels']==v['display_pixels']==[1682,1189]
assert len(obs['observations'])==6 and all(o['pdf_page'] in [1,2] and o['locator'] and o['status'] for o in obs['observations'])
assert obs['identity']['year_as_printed']==1917 and obs['identity']['author_as_printed']=='Dr. Chr. Johnen'
assert not obs['identity']['Mentz_1912_edition'] and not obs['identity']['complete_book_verified']
assert obs['no_extra_crop_OCR_text_extraction_or_views'] and obs['native_DCS_CATMuS_body_reads']==0
guards=[]
for tag in ['E755_acquire_v1','E755_audit_v1','E755_render_v1']:
    g=load('logs/storage_resume_2026_10_03/'+tag+'_guard.json')
    assert g['worker_returncode']==0 and not g['storage_events'] and g['stop_reason'] is None
    guards.append(tag)
r=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS',P1='PASS_BYTE_AND_PAGECOUNT_ONLY',
       P2='PASS_IDENTITY_ONLY_SINGLE_OBSERVER',source_bytes=len(source),pagecount=41,views=2,
       observations=6,checked_bindings=len(checked),clean_guards=guards,producer_imports=False,
       scope_closed=True,rule_content_admitted=False,visual_readings_externally_certified=False,
       limits='Same-agent observation record checked for lineage/geometry/gates; not an independent historical transcription')
with (root/'results/E755/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
print(json.dumps(r))
