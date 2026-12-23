"""Independent frozen-evidence audit; no producer imports, pixels or new source views."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,struct
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads((root/p).read_text())
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
bindings={}
for name in ['E766_preregistration.json','E766_code_freeze.json','E766_visual_freeze.json']:
    for p,h in read('data/metadata/'+name)['bindings'].items():assert sha(p)==h,p;bindings[p]=h
r=read('results/E766/v1/render_freeze.json');a=read('results/E766/v1/render_audit.json')
o=read('results/E766/v1/visual_observations.json');e=read('data/metadata/E766_exposure_log.json')
pages=[13,14,15,18,19];printed=[380,381,382,385,386]
assert r['selected_PDF_pages']==pages and a['status']=='PASS' and a['before_views']
assert o['source_sha256']==r['source_sha256']==a['source_sha256']==sha(o['source'])
assert [x['PDF_page'] for x in o['views']]==pages
assert [int(x['printed_page']) for x in o['views']]==printed
assert len(o['views'])==5 and sum(x['views'] for x in o['views'])==5
assert set(r['files'])=={v['path'] for v in o['views']}
notes=sorted((root/'results/E766/v1/view_notes').glob('*.json'));assert len(notes)==5
observations=[]
for v in o['views']:
    assert v==read(f"results/E766/v1/view_notes/{v['PDF_page']}.json")
    assert stamp(a['utc'])<stamp(v['recorded_utc'])<stamp(o['utc'])
    assert v['full_page_visible'] and v['prose_readable'] and not v['diagram_transcription_certified']
    assert v['transport_resized'] and v['requested_detail']=='original'
    body=(root/v['path']).read_bytes();assert hashlib.sha256(body).hexdigest()==r['files'][v['path']]['sha256']
    assert body[:8]==b'\x89PNG\r\n\x1a\n' and body[12:16]==b'IHDR'
    width,height=struct.unpack('>II',body[16:24]);assert [width,height]==v['source_dimensions']
    prior=next(x for x in a['geometry'] if x['PDF_page']==v['PDF_page'])
    assert prior['actual']==prior['expected']==[width,height]
    assert all(x>y for x,y in zip(v['source_dimensions'],v['delivered_dimensions']))
    assert v['limitations'] and all(x['locator'] and x['layer'] and x['paraphrase'] for x in v['observations'])
    observations.extend(v['observations'])
assert len(observations)==o['observations_count']==18 and len({x['id'] for x in observations})==18
greek=next(x for x in observations if x['id']=='15d')
assert greek['literal']=='Archiv f. Papyruskunde. Bd. VIII (1929) S. 34 ff.'
assert 'Greek' in greek['paraphrase'] and o['distinct_Greek_citation']['no_Roman_or_medieval_rule_admission']
assert not o['components']['exact_Roman_corpus_edition_or_shelfmark']
required=['complete_principal_inventory','complete_auxiliary_assignment_inventory','deterministic_all_composition_rules','two_complete_source_labelled_whole_word_derivations']
assert not any(o['components'][k] for k in required) and o['components']['conceptual_main_plus_spatial_auxiliary']
assert o['P1']=='PASS_FIXED_PAGE_COVERAGE_ONLY' and o['P2'].startswith('NOT_READY') and o['P3'].startswith('NOT_READY')
assert not o['coverage']['complete_article_read'] and o['coverage']['visible_footnotes_read']
assert e['PDF_pages_viewed_once']==pages and e['printed_pages_exposed']==printed
assert e['total_distinct_E752_source_pages_visually_exposed_across_scopes']==7 and e['previous_E752_two_views_separate']
assert all(e[k]==0 for k in ['network_requests','crops_zoom_OCR_explicit_text_extractions','native_DCS_CATMuS_body_reads','protected_body_reads','new_native_images'])
assert e['documentary_development'] and not e['future_pristine_evaluation_claimed']
guards={}
for tag in ['E766_registration_v1','E766_code_freeze_v1','E766_render_v1','E766_render_audit_v1','E766_render_audit_bundled_v2','E766_render_audit_bundled_v3','E766_visual_freeze_v1']:
    g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json')
    assert not g['stop_reason'] and not g['storage_events']
    expected=1 if tag in ['E766_render_audit_v1','E766_render_audit_bundled_v2'] else 0
    assert g['worker_returncode']==expected,(tag,g['worker_returncode'])
    guards[tag]=g['worker_returncode']
assert 'ModuleNotFoundError' in (root/'logs/storage_resume_2026_10_03/E766_render_audit_v1.log').read_text()
failed=read('logs/E766_bundled_audit_supervisor.json');passed=read('logs/E766_bundled_audit_supervisor_v3.json')
assert failed['returncode']==1 and 'PIL' in failed['stderr'] and failed['child_ended']
assert passed['returncode']==0 and passed['child_ended'] and not passed['timeout']
assert passed['inherited_base_PYTHONPATH_and_PYTHONHOME_removed'] and passed['source_free_dependency_preflight']=='DEPENDENCIES_PASS'
assert r['all_launched_children_ended'] and all(x['child_ended'] for x in r['runs'])
assert stamp(read('data/metadata/E766_code_freeze.json')['utc'])<stamp(read('logs/E766_renderer_1_start.json')['utc'])<stamp(a['utc'])
result=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_MECHANICAL_AND_RECORD_CHECKS',
    P1=o['P1'],P2=o['P2'],P3=o['P3'],views=5,observations=18,checked_bindings=len(bindings),
    producer_imports=False,failed_pre_view_runtime_launches_preserved=2,guard_returncodes=guards,
    no_new_source_or_native_or_protected_body=True,scope_closed=True,external_peer_review=False,
    limits='Checks record integrity, render geometry, source-local observations and recorded omissions; not independent Fraktur/sign reading, author attribution or source-history certification')
with (root/'results/E766/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result))
