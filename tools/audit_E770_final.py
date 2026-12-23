"""Independent record/byte audit, no producer imports, image views or text extraction."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,struct
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
b={}
for n in ['preregistration','code_freeze','visual_freeze']:
    for p,h in read('data/metadata/E770_'+n+'.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
o=read('results/E770/v1/visual_observations.json');a=read('results/E770/v1/render_audit.json');r=read('results/E770/v1/render_freeze.json');e=read('data/metadata/E770_exposure_log.json');reg=read('data/metadata/E770_preregistration.json')
assert a['status']=='PASS' and a['before_views'] and a['pagecount']==19
assert sha(o['source'])==o['source_sha256']==a['source_sha256']==r['source_sha256']
assert (R/o['source']).stat().st_size==1014880
assert reg['selected_PDF_pages']==[v['PDF_page'] for v in o['views']]==list(range(3,13))
assert set(r['files'])=={v['path'] for v in o['views']}
assert len(list((R/'results/E770/v1/view_notes').glob('*.json')))==10
observations=[];previous=stamp(a['utc'])
for v in o['views']:
    assert v==read(f"results/E770/v1/view_notes/{v['PDF_page']:02}.json") and v['views']==1
    t=stamp(v['recorded_utc']);assert previous<t<stamp(o['utc']);previous=t
    raw=(R/v['path']).read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n'
    assert list(struct.unpack('>II',raw[16:24]))==v['source_dimensions']
    assert sha(v['path'])==r['files'][v['path']]['sha256']
    geom=next(g for g in a['geometry'] if g['PDF_page']==v['PDF_page']);assert geom['actual']==geom['expected']==v['source_dimensions']
    if v['PDF_page']==6:
        assert not v['full_page_visible'] and not v['prose_and_footnotes_readable'] and v['printed_page'] is None and v['delivered_dimensions'] is None and not v['observations']
        assert 'truncated' in ' '.join(v['limitations'])
    else:
        assert v['full_page_visible'] and v['prose_and_footnotes_readable'] and v['transport_resized']
        assert all(x>y>0 for x,y in zip(v['source_dimensions'],v['delivered_dimensions']))
    observations+=v['observations']
assert len(observations)==o['observations_count']==35
assert len({x['id'] for x in observations})==35 and all(x['locator'] and x['layer'] and x['paraphrase'] for x in observations)
assert o['P1']=='PARTIAL_PDF6_TRUNCATED_UNREAD' and o['P2']=='EXPLORATORY_REFERENCE_INVENTORY_ONLY' and o['P3']=='CLAIM_LAYER_INVENTORY_ONLY'
assert o['exploratory_outcome_conditioned'] and o['prior_failed_gates_unchanged'] and not o['whole_article_read'] and not o['original_physical_edition_completeness'] and o['no_productive_encoder_or_native_values']
assert o['references'][0]['observation']=='03b' and o['references'][0]['year']==1893 and o['references'][0]['role']=='LOCATOR_ONLY'
assert o['references'][1]['year']==1914 and o['references'][1]['role']=='SEPARATE_WITNESS_LOCATOR_ONLY'
assert 'UNKNOWN' in o['references'][2]['title'] and o['references'][2]['role']=='INCOMPLETE_UNCERTAIN_LOCATOR'
prior=set(reg['prior_viewed_PDF_pages']);new=set(e['PDF_pages_view_attempted_once'])
assert not prior&new and prior|new==set(range(1,20)) and e['prior_distinct_PDF_pages']==sorted(prior)
assert e['total_distinct_attempted']==19 and e['total_distinct_successfully_read']==18 and e['unread_attempts']==[6]
assert e['PDF_pages_successfully_read']==[3,4,5,7,8,9,10,11,12] and not e['remaining_never_attempted'] and not e['pristine_evaluation_claimed']
assert all(e[k]==0 for k in ['network_requests','OCR_crops_zoom_explicit_text_extractions','native_DCS_CATMuS_body_reads','protected_body_reads','new_native_images','repeated_views'])
for tag in ['registration','code_prepare','code_freeze','render','render_audit','visual_freeze']:
    g=read('logs/storage_resume_2026_10_03/E770_'+tag+'_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
sup=read('logs/E770_render_audit_supervisor.json');assert sup['child_ended'] and not sup['timeout'] and sup['returncode']==0 and sup['base_inherited_paths_removed']
assert r['child_ended'] and not r['timeout'] and r['returncode']==0
assert stamp(read('data/metadata/E770_code_freeze.json')['utc'])<stamp(read('logs/E770_renderer_start.json')['utc'])<stamp(a['utc'])
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_RECORD_AND_BYTE_CHECKS',P1=o['P1'],P2=o['P2'],P3=o['P3'],checked_bindings=len(b),view_attempts=10,readable_pages=9,observations=35,scope_closed=True,producer_imports=False,external_peer_review=False,prior_failed_gates_unchanged=True,limits='Mechanical record/source/render/exposure consistency only; PDF6 unread, historical interpretation and original editions not independently certified.')
with (R/'results/E770/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
