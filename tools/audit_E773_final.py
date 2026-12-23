"""Independent exact record/source/render checks; no producer import or new view."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,struct
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
b={}
for n in ['preregistration','code_freeze','visual_freeze']:
    for p,h in read(f'data/metadata/E773_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
o=read('results/E773/v1/visual_observations.json');a=read('results/E773/v1/render_audit.json');r=read('results/E773/v1/render_freeze.json');e=read('data/metadata/E773_exposure_log.json')
assert a['status']=='PASS' and a['before_views'] and a['pagecount']==392
assert sha(o['source'])==o['source_sha256']==a['source_sha256']==r['source_sha256'] and (R/o['source']).stat().st_size==21591516
assert [v['PDF_page'] for v in o['views']]==list(range(1,11)) and set(r['files'])=={v['path'] for v in o['views']}
assert len(list((R/'results/E773/v1/view_notes').glob('*.json')))==10
prev=stamp(a['utc']);obs=[]
for v in o['views']:
    assert v==read(f"results/E773/v1/view_notes/{v['PDF_page']:02}.json") and v['views']==1 and v['printed_page'] is None
    t=stamp(v['recorded_utc']);assert prev<t<stamp(o['utc']);prev=t
    raw=(R/v['path']).read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n' and list(struct.unpack('>II',raw[16:24]))==v['source_dimensions']
    assert sha(v['path'])==r['files'][v['path']]['sha256'] and len(raw)==r['files'][v['path']]['bytes']
    g=next(g for g in a['geometry'] if g['PDF_page']==v['PDF_page']);assert g['actual']==g['expected']==v['source_dimensions']==v['delivered_dimensions']
    assert not v['transport_resized'] and v['full_page_visible'] and v['relevant_content_readable']
    obs+=v['observations']
assert len(obs)==len({x['id'] for x in obs})==o['observations_count']==20 and all(x['locator'] and x['layer'] and x['paraphrase'] for x in obs)
assert o['P1']=='PASS_VISUAL_EDITION_IDENTITY_ONLY' and o['P2']=='LIMITED_OBSERVED_MAPPING_UNNUMBERED_PAGES_ONLY' and o['P3']=='PARTIAL_EDITORIAL_SIGLA_ONLY_NO_NUMBERED_TABLE_LOCATOR'
assert o['titlepage_PDF_page']==7 and o['year_literal']=='MDCCCLXXXXIII' and o['year_reading']==1893 and o['edition_number'] is None
assert o['copy_marks']['Boston_bookplate_PDF_page']==2 and o['copy_marks']['digitization_year']==2011 and o['copy_marks']['mark_role_unknown']
assert o['sigla_page']['PDF_page']==10 and o['sigla_page']['numbered_entries']==25 and o['sigla_page']['heterogeneous_roles'] and o['sigla_page']['uncertain_small_letters_not_normalized']
assert not o['whole_book_read'] and not o['physical_collation_complete'] and o['container392_vs_catalogue394_unresolved'] and o['Greek_epigraph_diplomatic_reading_unverified'] and o['no_full_encoder_or_native_fit']
assert e['PDF_pages_viewed_once']==list(range(1,11)) and e['distinct_source_pages_viewed']==10 and e['remaining_unviewed_PDF_pages']==list(range(11,393))
assert not e['pristine_evaluation_claimed'] and e['source_count_conflict_unresolved'] and e['all_actual_printed_folio_labels_unknown_or_unobserved']
assert all(e[k]==0 for k in ['network_requests','OCR_crops_zoom_explicit_text_extractions','native_DCS_CATMuS_protected_body_reads','new_native_images','repeated_views'])
for tag in ['registration','code_prepare','code_freeze','render','render_audit','visual_freeze']:
    g=read(f'logs/storage_resume_2026_10_03/E773_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
sup=read('logs/E773_render_audit_supervisor.json');assert sup['child_ended'] and not sup['timeout'] and sup['returncode']==0 and sup['base_inherited_paths_removed']
assert r['child_ended'] and not r['timeout'] and r['returncode']==0
assert stamp(read('data/metadata/E773_code_freeze.json')['utc'])<stamp(read('logs/E773_renderer_start.json')['utc'])<stamp(a['utc'])
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_RECORD_AND_BYTE_CHECKS',P1=o['P1'],P2=o['P2'],P3=o['P3'],checked_bindings=len(b),view_attempts=10,observations=20,scope_closed=True,producer_imports=False,external_peer_review=False,limits='Recorded identity/readability/omissions/source/render consistency, not independent paleographic reading, complete edition, original rules or physical collation; small marks/Greek/sigla uncertainties preserved.')
with (R/'results/E773/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
