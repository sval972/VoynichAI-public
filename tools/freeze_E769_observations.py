from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
root=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def read(p):return json.loads((root/p).read_text())
def write(p,r):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
views=[read(f'results/E769/v1/view_notes/{i:02d}.json') for i in [1,2]]
assert [v['PDF_page'] for v in views]==[1,2] and all(v['views']==1 for v in views)
assert all(v['printed_page'] is None for v in views)
obs=[o for v in views for o in v['observations']];assert len(obs)==8
r=dict(utc=datetime.now(timezone.utc).isoformat(),source='data/raw/external_methods/E752/source_entity.bin',
    source_sha256=sha('data/raw/external_methods/E752/source_entity.bin'),views=views,observations_count=len(obs),
    exploratory_outcome_conditioned=True,prior_E752_E766_gates_unchanged=True,scope_closed=True,
    P1='PASS_FIXED_PAGE_COVERAGE_WITH_UNNUMBERED_PAGES',P2='NOT_READY_EXACT_ROMAN_NOTE_CORPUS_LOCATOR',
    reference_components=dict(cover_journal_volume_issue_year_publisher=True,ancient_canonical_testimonies=True,
        incomplete_Schoene_volume_page_reference=True,CNT_expanded=False,exact_corpus_title_editor_year_edition=False),
    container_count_clarification='19 PDF pages includes at least one unnumbered offprint cover, not19 verified article body pages',
    article_printed_page_offset_unknown=True,whole_article_read=False,
    no_grammatical_encoder_or_native_values=True)
write('results/E769/v1/visual_observations.json',r)
e=dict(utc=r['utc'],PDF_pages_viewed_once=[1,2],printed_article_folio_numbers_not_established=True,
    footer24_recorded_role_unknown=True,documentary_development=True,exploratory_not_forecast_confirmation=True,
    future_pristine_evaluation_claimed=False,network_requests=0,OCR_crops_zoom_explicit_text_extractions=0,
    native_DCS_CATMuS_body_reads=0,protected_body_reads=0,new_native_images=0,
    earlier_E752_and_E766_views_not_reopened=True,total_distinct_source_PDF_pages_viewed_across_scopes=9,
    remaining_unviewed_PDF_pages=list(range(3,13)),transport_resizing_disclosed=True)
write('data/metadata/E769_exposure_log.json',e)
paths=['results/E769/v1/view_notes/01.json','results/E769/v1/view_notes/02.json','results/E769/v1/visual_observations.json',
    'data/metadata/E769_exposure_log.json','results/E769/v1/render_freeze.json','results/E769/v1/render_audit.json',
    'tools/freeze_E769_observations.py','logs/E769_render_audit_supervisor.json']
write('data/metadata/E769_visual_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_final_audit=True,
    bindings={p:sha(p) for p in paths}))
print(json.dumps(dict(views=2,observations=len(obs),P2=r['P2'],exploratory=True)))
