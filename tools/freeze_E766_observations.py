from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
root=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256((root/p).read_bytes()).hexdigest()
def load(p):return json.loads((root/p).read_text())
def write(p,r):
    with (root/p).open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.write('\n')
pages=[13,14,15,18,19]
notes=[load(f'results/E766/v1/view_notes/{i}.json') for i in pages]
assert [n['PDF_page'] for n in notes]==pages and all(n['views']==1 for n in notes)
assert [n['printed_page'] for n in notes]==['380','381','382','385','386']
obs=[o for n in notes for o in n['observations']];assert len(obs)==18
r=dict(utc=datetime.now(timezone.utc).isoformat(),source='data/raw/external_methods/E752/source_entity.bin',
    source_sha256=sha('data/raw/external_methods/E752/source_entity.bin'),views=notes,observations_count=len(obs),
    coverage=dict(fixed_pages_readable=True,visible_footnotes_read=True,complete_article_read=False,
        first_twelve_PDF_pages_not_viewed=True,old_E752_pages16_17_not_reopened=True),
    P1='PASS_FIXED_PAGE_COVERAGE_ONLY',P2='NOT_READY_EXACT_ROMAN_EDITION_OR_WITNESS_LOCATOR',
    P3='NOT_READY_INCOMPLETE_OPERATIONAL_MAPPING',
    components=dict(conceptual_main_plus_spatial_auxiliary=True,complete_principal_inventory=False,
        complete_auxiliary_assignment_inventory=False,deterministic_all_composition_rules=False,
        two_complete_source_labelled_whole_word_derivations=False,exact_Roman_corpus_edition_or_shelfmark=False),
    distinct_Greek_citation=dict(observation='15d',literal='Archiv f. Papyruskunde. Bd. VIII (1929) S. 34 ff.',
        scope='Greek word-note discussion only',article_title_unknown=True,URL_unknown=True,
        no_Roman_or_medieval_rule_admission=True),
    no_native_language_key_or_translation=True,scope_closed=True)
write('results/E766/v1/visual_observations.json',r)
exposure=dict(utc=r['utc'],PDF_pages_viewed_once=pages,printed_pages_exposed=[380,381,382,385,386],
    documentary_development=True,future_pristine_evaluation_claimed=False,
    network_requests=0,crops_zoom_OCR_explicit_text_extractions=0,native_DCS_CATMuS_body_reads=0,
    protected_body_reads=0,new_native_images=0,previous_E752_two_views_separate=True,
    total_distinct_E752_source_pages_visually_exposed_across_scopes=7,
    all_views_transport_resized=True,source_144dpi_full_page_PNGs_preserved=True)
write('data/metadata/E766_exposure_log.json',exposure)
paths=[f'results/E766/v1/view_notes/{i}.json' for i in pages]+['results/E766/v1/visual_observations.json',
    'data/metadata/E766_exposure_log.json','results/E766/v1/render_freeze.json','results/E766/v1/render_audit.json',
    'tools/freeze_E766_observations.py','logs/E766_bundled_audit_supervisor.json','logs/E766_bundled_audit_supervisor_v3.json',
    'tools/run_E766_render_audit_bundled.py','tools/run_E766_render_audit_bundled_v3.py']
write('data/metadata/E766_visual_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),
    before_final_audit=True,bindings={p:sha(p) for p in paths}))
print(json.dumps(dict(frozen_views=5,observations=18,P2=r['P2'],P3=r['P3'])))
