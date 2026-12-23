from pathlib import Path
from datetime import datetime,timezone
from PIL import Image
import json,hashlib
R=Path(__file__).resolve().parents[1];sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
def read(p):return json.loads((R/p).read_text())
b={}
for n in ['preregistration','code_freeze']:
    for p,h in read(f'data/metadata/E778_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
reg=read('data/metadata/E778_preregistration.json');pix=read('results/E778/v1/pixel_audit.json');freeze=read('results/E778/v1/render_crop_freeze.json')
assert pix['status']=='PASS_PIXELS_AND_SCOPE_ONLY' and pix['files']==freeze['files']
for p,h in freeze['files'].items():assert sha(p)==h,p
notes=[read(f'results/E778/v1/views/{k}.json') for k in ['full']+list(map(str,range(59,66)))]
assert len(list((R/'results/E778/v1/views').glob('*.json')))==8
prev=datetime.fromisoformat(pix['utc']);ready=True
for index,n in enumerate(notes):
    now=datetime.fromisoformat(n['recorded_utc']);assert now>prev;prev=now
    assert n['views_in_E778']==1 and n['unblinded_same_observer'] and not n['independent_human_reader'] and not n['numerical_component_analysis']
    assert list(Image.open(R/n['image']).size)==n['source_dimensions']==n['delivered_dimensions'] and not n['tool_resized']
    assert n['image']==('results/E778/v1/pages/page-127.png' if index==0 else f"results/E778/v1/crops/row-{index+58}.png")
    ready=ready and n['full_image_visible'] and n['complete_sign_or_labels_readable']
    if index:ready=ready and n['margin_at_least_8_pixels'] and n['neighboring_label_or_row_ink'] is False
assert notes[0]['literal_labels']=={str(r['row']):r['label'] for r in reg['rows']} or not ready
for tag in ['registration','qualification','code_freeze','render','pixels','full_view_v2']+['view_'+str(i) for i in range(59,66)]:
    g=read(f'logs/storage_resume_2026_10_03/E778_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not (R/'results/E778/v1/measurements').exists()
addendum=read('data/metadata/E778_operational_audit_addendum.json')
for p,h in addendum['bindings'].items():assert sha(p)==h,p
assert addendum['source_image_views_before_addendum']==2 and addendum['old_full_view_guard_returncode']==2
assert read('logs/storage_resume_2026_10_03/E778_full_view_v1_guard.json')['worker_returncode']==2

annotation=dict(utc=datetime.now(timezone.utc).isoformat(),before_component_analysis=True,P1='PASS_SINGLE_OBSERVER_SUPPLIED_REGION_ADMISSION_ONLY' if ready else 'NOT_READY',notes=notes,rows=reg['rows'],crop_coordinates_changed=False,independent_human_reader=False)
with (R/'results/E778/v1/annotation_observations.json').open('x',encoding='utf-8') as f:json.dump(annotation,f,indent=2);f.write('\n')
paths=list(freeze['files'])+[f'results/E778/v1/views/{k}.json' for k in ['full']+list(map(str,range(59,66)))]+['results/E778/v1/annotation_observations.json','results/E778/v1/pixel_audit.json','results/E778/v1/render_crop_freeze.json']
with (R/'data/metadata/E778_annotation_freeze.json').open('x',encoding='utf-8') as f:json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),before_component_analysis=True,bindings={p:sha(p) for p in paths}),f,indent=2);f.write('\n')
exposure=dict(utc=datetime.now(timezone.utc).isoformat(),documentary_development=True,PDF_pages_rendered=[127],dpi=288,full_page_views=1,derived_crop_views=7,new_distinct_source_pages=0,OCR_added=0,text_extractions=0,network_requests=0,new_native_images=0,protected_body_reads=0,pristine_claim=False,old_E770_PDF6_unread_unchanged=True)
with (R/'data/metadata/E778_exposure_log.json').open('x',encoding='utf-8') as f:json.dump(exposure,f,indent=2);f.write('\n')
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_SCOPED_RECORD_AND_PIXEL_AUDIT',P0='PARTIAL_DELAYED_FULL_VIEW_CHECKPOINT_AND_POST_EXPOSURE_OPERATIONAL_AUDIT_ADDENDUM',P1=annotation['P1'],checked_bindings=len(b),exact_crop_channel_values=pix['exact_crop_channel_values'],views=8,regions=7,no_component_measurements=True,scope_closed=True,external_peer_review=False,producer_imports=False)
with (R/'results/E778/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
