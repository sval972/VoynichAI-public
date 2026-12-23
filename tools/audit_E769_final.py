"""Independent frozen source/read/exposure audit; no producer or new image views."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,struct
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
b={}
for name in ['E769_preregistration.json','E769_code_freeze.json','E769_visual_freeze.json']:
    for p,h in read('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p;b[p]=h
o=read('results/E769/v1/visual_observations.json');r=read('results/E769/v1/render_freeze.json');a=read('results/E769/v1/render_audit.json')
assert a['status']=='PASS' and a['before_views'] and a['pagecount']==19
assert o['source_sha256']==r['source_sha256']==a['source_sha256']==sha(o['source'])
assert [v['PDF_page'] for v in o['views']]==[1,2] and sum(v['views'] for v in o['views'])==2
assert set(r['files'])=={v['path'] for v in o['views']}
assert len(list((root/'results/E769/v1/view_notes').glob('*.json')))==2
observations=[]
for v in o['views']:
    assert v==read(f"results/E769/v1/view_notes/{v['PDF_page']:02d}.json")
    assert stamp(a['utc'])<stamp(v['recorded_utc'])<stamp(o['utc'])
    assert v['full_page_visible'] and v['prose_readable'] and v['printed_page'] is None and v['printed_page_status']
    assert v['requested_detail']=='original' and v['transport_resized']
    body=(root/v['path']).read_bytes();assert sha(v['path'])==r['files'][v['path']]['sha256']
    assert body[:8]==b'\x89PNG\r\n\x1a\n' and list(struct.unpack('>II',body[16:24]))==v['source_dimensions']
    geom=next(x for x in a['geometry'] if x['PDF_page']==v['PDF_page']);assert geom['actual']==geom['expected']==v['source_dimensions']
    assert all(x>y for x,y in zip(v['source_dimensions'],v['delivered_dimensions']))
    observations.extend(v['observations'])
assert len(observations)==o['observations_count']==8 and len({x['id'] for x in observations})==8
assert all(x['layer'] and x['locator'] and x['paraphrase'] for x in observations)
assert o['exploratory_outcome_conditioned'] and o['prior_E752_E766_gates_unchanged'] and not o['whole_article_read']
assert not o['reference_components']['CNT_expanded'] and not o['reference_components']['exact_corpus_title_editor_year_edition']
assert o['P1']=='PASS_FIXED_PAGE_COVERAGE_WITH_UNNUMBERED_PAGES' and o['P2']=='NOT_READY_EXACT_ROMAN_NOTE_CORPUS_LOCATOR'
assert o['article_printed_page_offset_unknown'] and 'offprint cover' in o['container_count_clarification']
assert o['views'][1]['footer_numeric_literal']=='24'
e=read('data/metadata/E769_exposure_log.json')
assert e['PDF_pages_viewed_once']==[1,2] and e['total_distinct_source_PDF_pages_viewed_across_scopes']==9
assert e['remaining_unviewed_PDF_pages']==list(range(3,13)) and e['exploratory_not_forecast_confirmation']
assert all(e[k]==0 for k in ['network_requests','OCR_crops_zoom_explicit_text_extractions','native_DCS_CATMuS_body_reads','protected_body_reads','new_native_images'])
assert not e['future_pristine_evaluation_claimed']
for tag in ['E769_registration_v1','E769_code_freeze_v1','E769_render_v1','E769_render_audit_v1','E769_visual_freeze_v1']:
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
sup=read('logs/E769_render_audit_supervisor.json');assert sup['child_ended'] and not sup['timeout'] and sup['returncode']==0 and sup['base_inherited_paths_removed']
assert r['child_ended'] and not r['timeout'] and r['returncode']==0
assert stamp(read('data/metadata/E769_code_freeze.json')['utc'])<stamp(read('logs/E769_renderer_start.json')['utc'])<stamp(a['utc'])
value=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_MECHANICAL_AND_RECORD_CHECKS',
    P1=o['P1'],P2=o['P2'],checked_bindings=len(b),views=2,observations=8,exploratory_not_forecast_confirmation=True,
    prior_failed_gates_unchanged=True,container_cover_clarification_preserved=True,producer_imports=False,
    scope_closed=True,no_native_or_protected_body=True,external_peer_review=False,
    limits='Checks frozen records, source/render geometry, view/order/uncertainty and omissions; cannot independently certify visual historical readings or source claims')
with (root/'results/E769/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(value,f,indent=2);f.write('\n')
print(json.dumps(value))
