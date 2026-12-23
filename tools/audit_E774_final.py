"""Separate record/source/render/exposure checker, no producer imports/new views."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,struct
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
b={}
for n in ['preregistration','code_freeze','visual_freeze']:
    for p,h in read(f'data/metadata/E774_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
reg=read('data/metadata/E774_preregistration.json');o=read('results/E774/v1/visual_observations.json');a=read('results/E774/v1/render_audit.json');r=read('results/E774/v1/render_freeze.json');e=read('data/metadata/E774_exposure_log.json')
assert a['status']=='PASS' and a['before_views'] and a['pagecount']==392
assert sha(o['source'])==o['source_sha256']==a['source_sha256']==r['source_sha256'] and (R/o['source']).stat().st_size==21591516
assert reg['selected_PDF_pages']==[v['PDF_page'] for v in o['views']]==list(range(11,27)) and set(r['files'])=={v['path'] for v in o['views']}
assert len(list((R/'results/E774/v1/view_notes').glob('*.json')))==16
obs=[];prev=stamp(a['utc'])
for v in o['views']:
    assert v==read(f"results/E774/v1/view_notes/{v['PDF_page']:02}.json") and v['views']==1
    t=stamp(v['recorded_utc']);assert prev<t<stamp(o['utc']);prev=t
    raw=(R/v['path']).read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n' and list(struct.unpack('>II',raw[16:24]))==v['source_dimensions']
    assert sha(v['path'])==r['files'][v['path']]['sha256'] and len(raw)==r['files'][v['path']]['bytes']
    g=next(x for x in a['geometry'] if x['PDF_page']==v['PDF_page']);assert g['actual']==g['expected']==v['source_dimensions']==v['delivered_dimensions']==[1096,1804]
    assert not v['transport_resized'] and v['full_page_visible'] and v['relevant_content_readable']
    assert o['observed_folio_pairs'][str(v['PDF_page'])]==v['printed_page'];obs+=v['observations']
assert o['views'][0]['printed_page'] is None and o['views'][0]['footer_numeric_literal']=='2' and o['views'][0]['footer_role_unknown']
assert [v['printed_page'] for v in o['views'][1:]]==['6','7','8','9','10','11','12','13','14','15','16','17','18','19','20']
assert len(obs)==len({x['id'] for x in obs})==o['observations_count']==72 and all(x['locator'] and x['layer'] and x['paraphrase'] for x in obs)
assert o['P1']=='PASS_FIXED_COVERAGE_ONLY_WITH_RECORDED_LOCAL_UNCERTAINTIES' and o['P2']=='EDITORIAL_SOURCE_POLICY_INVENTORY_ONLY' and o['P3']=='NOT_READY_OPERATIONAL_WORD_ENCODER'
assert len(o['missing_encoder_components'])==3 and all(o['source_policy'].values())
assert o['exploratory_outcome_conditioned'] and o['prior_partial_or_failed_gates_unchanged'] and o['no_general_offset'] and not o['full_diplomatic_transcription']
assert not o['whole_book_read'] and not o['physical_collation_complete'] and o['container392_vs_catalogue394_unresolved'] and o['B_W_not_original_ink'] and o['no_encoder_implementation_or_native_fit']
prior=read('data/metadata/E773_exposure_log.json')['PDF_pages_viewed_once'];assert prior==reg['prior_viewed_PDF_pages']==e['prior_E773_pages']==list(range(1,11))
new=e['PDF_pages_viewed_once'];assert new==list(range(11,27)) and not set(prior)&set(new) and sorted(prior+new)==e['all_distinct_viewed_PDF_pages']==list(range(1,27))
assert e['remaining_unviewed_PDF_pages']==list(range(27,393)) and not e['pristine_evaluation_claimed'] and e['count_conflict_unresolved'] and e['source_color_reports_not_observed_original_color']
assert all(e[k]==0 for k in ['network_requests','OCR_crops_zoom_explicit_text_extractions','native_DCS_CATMuS_protected_body_reads','new_native_images','repeated_views'])
for tag in ['registration','code_prepare','code_freeze','render','render_audit','visual_freeze']:
    g=read(f'logs/storage_resume_2026_10_03/E774_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
sup=read('logs/E774_render_audit_supervisor.json');assert sup['child_ended'] and not sup['timeout'] and sup['returncode']==0 and sup['base_inherited_paths_removed']
assert r['child_ended'] and not r['timeout'] and r['returncode']==0
assert stamp(read('data/metadata/E774_code_freeze.json')['utc'])<stamp(read('logs/E774_renderer_start.json')['utc'])<stamp(a['utc'])
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_RECORD_AND_BYTE_CHECKS',P1=o['P1'],P2=o['P2'],P3=o['P3'],checked_bindings=len(b),view_attempts=16,observations=72,scope_closed=True,producer_imports=False,external_peer_review=False,limits='Frozen record/source/render/gate/exposure consistency, not independent historical/Latin/paleographic reading or full apparatus transcription. Earlier partial/failed gates unchanged.')
with (R/'results/E774/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
