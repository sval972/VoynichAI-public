"""Freeze ten manual opening-page records, no new pixels or source text."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
views=[read(f'results/E773/v1/view_notes/{i:02}.json') for i in range(1,11)]
assert all(v['views']==1 and v['printed_page'] is None for v in views)
assert sum(len(v['observations']) for v in views)==20
v=dict(utc=datetime.now(timezone.utc).isoformat(),source='data/raw/external_methods/E772/entity.bin',source_sha256=sha('data/raw/external_methods/E772/entity.bin'),views=views,observations_count=20,
    P1='PASS_VISUAL_EDITION_IDENTITY_ONLY',P2='LIMITED_OBSERVED_MAPPING_UNNUMBERED_PAGES_ONLY',P3='PARTIAL_EDITORIAL_SIGLA_ONLY_NO_NUMBERED_TABLE_LOCATOR',scope_closed=True,
    titlepage_PDF_page=7,title='Commentarii notarum Tironianarum',editor_literal='GVILELMVS SCHMITZ',place_literal='LIPSIAE',publisher_literal='IN AEDIBVS B. G. TEVBNERI',year_literal='MDCCCLXXXXIII',year_reading=1893,edition_number=None,
    copy_marks=dict(Boston_bookplate_PDF_page=2,digitization_notice_PDF_page=3,digitization_year=2011,handwritten_numeric_mark='2110.26',mark_role_unknown=True),
    sigla_page=dict(PDF_page=10,numbered_entries=25,heterogeneous_roles=True,gloss_and_main_witness_separate=True,uncertain_small_letters_not_normalized=True),
    all_first10_fullpage_attempts_completed=True,Greek_epigraph_diplomatic_reading_unverified=True,whole_book_read=False,physical_collation_complete=False,container392_vs_catalogue394_unresolved=True,B_W_not_original_ink=True,no_full_encoder_or_native_fit=True,
    limitations=['Apparently blank/cover pages do not prove physical blankness.','Greek epigraph accents and partial copy marks not diplomatically certified.','Small sigla/place adjectives and Leiden terminal letters uncertain.','No printed folio observed, no general PDF-to-printed offset inferred.','No original rule/table contents, external historical review or native values admitted.'])
write('results/E773/v1/visual_observations.json',v)
e=dict(utc=v['utc'],source=v['source'],source_sha256=v['source_sha256'],PDF_pages_viewed_once=list(range(1,11)),distinct_source_pages_viewed=10,remaining_unviewed_PDF_pages=list(range(11,393)),all_actual_printed_folio_labels_unknown_or_unobserved=True,documentary_development=True,pristine_evaluation_claimed=False,network_requests=0,OCR_crops_zoom_explicit_text_extractions=0,native_DCS_CATMuS_protected_body_reads=0,new_native_images=0,repeated_views=0,transport_resized=False,source_count_conflict_unresolved=True)
write('data/metadata/E773_exposure_log.json',e)
paths=[f'results/E773/v1/view_notes/{i:02}.json' for i in range(1,11)]+['results/E773/v1/visual_observations.json','data/metadata/E773_exposure_log.json','results/E773/v1/render_freeze.json','results/E773/v1/render_audit.json','tools/freeze_E773_observations.py','tools/audit_E773_final.py','logs/E773_render_audit_supervisor.json']
write('data/metadata/E773_visual_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_final_audit=True,bindings={p:sha(p) for p in paths}))
print(json.dumps(dict(attempts=10,observations=20,P1=v['P1'],P3=v['P3'])))
