"""Independent record/source/render checks; no producer imports or source re-views."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,struct
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def stamp(s):return datetime.fromisoformat(s.replace(' UTC','+00:00'))
b={}
for n in ['preregistration','code_freeze','visual_freeze']:
    for p,h in read(f'data/metadata/E775_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
reg=read('data/metadata/E775_preregistration.json');o=read('results/E775/v1/visual_observations.json');a=read('results/E775/v1/render_audit.json');r=read('results/E775/v1/render_freeze.json');e=read('data/metadata/E775_exposure_log.json')
assert a['status']=='PASS' and a['before_views'] and a['pagecount']==392
assert sha(o['source'])==o['source_sha256']==a['source_sha256']==r['source_sha256'] and (R/o['source']).stat().st_size==21591516
assert reg['selected_PDF_pages']==[v['PDF_page'] for v in o['views']]==list(range(120,133)) and set(r['files'])=={v['path'] for v in o['views']}
assert len(list((R/'results/E775/v1/view_notes').glob('*.json')))==13
obs=[];prev=stamp(a['utc'])
for v in o['views']:
    assert v==read(f"results/E775/v1/view_notes/{v['PDF_page']}.json") and v['views']==1
    t=stamp(v['recorded_utc']);assert prev<t<stamp(o['utc']);prev=t
    raw=(R/v['path']).read_bytes();assert raw[:8]==b'\x89PNG\r\n\x1a\n' and list(struct.unpack('>II',raw[16:24]))==v['source_dimensions']
    assert sha(v['path'])==r['files'][v['path']]['sha256'] and len(raw)==r['files'][v['path']]['bytes']
    g=next(g for g in a['geometry'] if g['PDF_page']==v['PDF_page']);assert g['actual']==g['expected']==v['source_dimensions']==v['delivered_dimensions']
    assert not v['transport_resized'] and v['full_page_visible'] and v['relevant_content_readable'];obs+=v['observations']
assert len(obs)==len({x['id'] for x in obs})==o['observations_count']==28 and all(x['locator'] and x['layer'] and x['paraphrase'] for x in obs)
assert o['table_mappings']=={'125':'Tab. 1.','127':'Tab. 2.','129':'Tab. 3.','131':'Tab. 4.'}
assert o['index_observed_pairs']=={'120':'114','121':'115','122':'116','123':'117'} and o['apparently_blank_PDF_pages']==[124,126,128,130,132]
assert {str(v['PDF_page']):v['printed_table_label'] for v in o['views'] if v['printed_table_label']}==o['table_mappings']
assert {str(v['PDF_page']):v['printed_page'] for v in o['views'] if v['printed_page']}==o['index_observed_pairs']
assert o['P1']=='PASS_FIXED_COVERAGE_ONLY_WITH_LOCAL_TRANSCRIPTION_LIMITS' and o['P2']=='PASS_LOCATED_TABLE_PAGE_ONLY' and o['P3']=='EXACT_OBSERVED_PDF_TO_TABLE_PAIRS_ONLY'
assert o['exploratory_outcome_conditioned'] and o['prior_failed_or_partial_gates_unchanged'] and o['supplement_band_not_main_witness'] and o['no_general_offset_or_table_formula']
assert not o['full_glyph_word_transcription'] and not o['physical_collation_complete'] and not o['whole_corpus_read'] and o['container392_vs_catalogue394_unresolved'] and o['no_measurement_encoder_or_native_fit']
d=read('results/E775/v1/record_discrepancy.json');old=next(x for x in read(d['old_record'])['observations'] if x['id']=='11b')['paraphrase']
assert old==d['old_paraphrase'] and sha(d['old_record'])==d['old_record_sha256'] and old[d['old_start']:d['old_end']]==d['old_literal']=='veritatis60'
assert d['status']==o['discrepancy_status']=='UNRESOLVED_PRIOR_OBSERVER_SUMMARY_VS_CURRENT_READINGS'
assert all(d[k] for k in ['old_record_is_observer_paraphrase_not_literal_source_quote','old_primary_page_not_reopened','no_source_error_or_observer_error_attribution','old_records_unchanged','not_a_semantic_ambiguity_or_historical_erratum_proof'])
assert 'veritates 2,60' in next(x for x in read(d['new_records'][0])['observations'] if x['id']=='122b')['literal']
assert next(x for x in read(d['new_records'][1])['observations'] if x['id']=='127c')['literal']=='60 veritates; 64 veritatis'
prior=read('data/metadata/E774_exposure_log.json')['all_distinct_viewed_PDF_pages'];new=e['PDF_pages_viewed_once']
assert prior==reg['prior_viewed_PDF_pages']==e['prior_E773_E774_pages']==list(range(1,27)) and new==list(range(120,133)) and not set(prior)&set(new)
assert sorted(prior+new)==e['all_distinct_viewed_PDF_pages'] and e['distinct_source_pages_viewed']==39
assert e['remaining_unviewed_PDF_pages']==list(range(27,120))+list(range(133,393)) and not e['pristine_evaluation_claimed'] and e['count_conflict_unresolved'] and e['old_Mentz_primary_not_reopened']
assert all(e[k]==0 for k in ['network_requests','OCR_crops_zoom_explicit_text_extractions','native_DCS_CATMuS_protected_body_reads','new_native_images','repeated_views'])
for tag in ['registration','code_prepare','code_freeze','render','render_audit','visual_freeze']:
    g=read(f'logs/storage_resume_2026_10_03/E775_{tag}_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
sup=read('logs/E775_render_audit_supervisor.json');assert sup['child_ended'] and not sup['timeout'] and sup['returncode']==0 and sup['base_inherited_paths_removed']
assert r['child_ended'] and not r['timeout'] and r['returncode']==0
assert stamp(read('data/metadata/E775_code_freeze.json')['utc'])<stamp(read('logs/E775_renderer_start.json')['utc'])<stamp(a['utc'])
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS',P0='PASS_SCOPED_RECORD_AND_BYTE_CHECKS',P1=o['P1'],P2=o['P2'],P3=o['P3'],checked_bindings=len(b),view_attempts=13,observations=28,located_table_pages=4,scope_closed=True,producer_imports=False,external_peer_review=False,unresolved_prior_summary_discrepancy=True,limits='Recorded layout/mapping/uncertainty/source/render consistency only, no independent transcription, primary Mentz rereading, historical erratum or complete encoder certification.')
with (R/'results/E775/v1/independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
