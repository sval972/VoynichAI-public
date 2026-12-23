"""Freeze manual documentary records; never reread images or source text."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,v):
    with (R/p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
views=[read(f'results/E770/v1/view_notes/{i:02}.json') for i in range(3,13)]
assert all(v['views']==1 for v in views)
assert [v['PDF_page'] for v in views if not v['prose_and_footnotes_readable']]==[6]
refs=[dict(id='CNT1893',title='Commentarii Notarum Tironianarum',editor='Wilhelm Schmitz',year=1893,place_literal='Lpz.',locator='S.10ff',edition_number=None,role='LOCATOR_ONLY',observation='03b'),
dict(id='Kassel1914',title='Die Kasseler Handschrift der Tironischen Noten',editor='Ferdinand Rueß',year=1914,place_literal='Lpz.u.Bln.',locator=None,edition_number=None,role='SEPARATE_WITNESS_LOCATOR_ONLY',observation='03c'),
dict(id='NM1869',title='UNKNOWN (provisional visual reading Palaeostenographicon)',editor='W.Schmitz (source statement)',year=1869,locator='pp89ff',edition_number=None,role='INCOMPLETE_UNCERTAIN_LOCATOR',observation='05e')]
o=dict(utc=datetime.now(timezone.utc).isoformat(),source='data/raw/external_methods/E752/source_entity.bin',source_sha256=sha('data/raw/external_methods/E752/source_entity.bin'),views=views,observations_count=sum(len(v['observations']) for v in views),references=refs,
    P1='PARTIAL_PDF6_TRUNCATED_UNREAD',P2='EXPLORATORY_REFERENCE_INVENTORY_ONLY',P3='CLAIM_LAYER_INVENTORY_ONLY',exploratory_outcome_conditioned=True,prior_failed_gates_unchanged=True,scope_closed=True,whole_article_read=False,original_physical_edition_completeness=False,no_productive_encoder_or_native_values=True,
    limitations=['PDF6 view attempt output truncated; no repeat or inferred printed label.','1869title and PDF12 one lexical label uncertain.','Same-agent reading; no external historical verification.','Greek1929vs1927 discrepancy remains; cover unnumbered and PDF2footer24 role unknown.'])
write('results/E770/v1/visual_observations.json',o)
e=dict(utc=o['utc'],PDF_pages_view_attempted_once=list(range(3,13)),PDF_pages_successfully_read=[3,4,5,7,8,9,10,11,12],unread_attempts=[6],prior_distinct_PDF_pages=[1,2,13,14,15,16,17,18,19],total_distinct_attempted=19,total_distinct_successfully_read=18,remaining_never_attempted=[],documentary_development=True,exploratory_not_forecast_confirmation=True,network_requests=0,OCR_crops_zoom_explicit_text_extractions=0,native_DCS_CATMuS_body_reads=0,protected_body_reads=0,new_native_images=0,repeated_views=0,transport_resizing_disclosed=True,pristine_evaluation_claimed=False)
write('data/metadata/E770_exposure_log.json',e)
paths=[f'results/E770/v1/view_notes/{i:02}.json' for i in range(3,13)]+['results/E770/v1/visual_observations.json','data/metadata/E770_exposure_log.json','results/E770/v1/render_freeze.json','results/E770/v1/render_audit.json','tools/freeze_E770_observations.py','tools/audit_E770_final.py','logs/E770_render_audit_supervisor.json']
write('data/metadata/E770_visual_freeze.json',dict(utc=datetime.now(timezone.utc).isoformat(),before_final_audit=True,bindings={p:sha(p) for p in paths}))
print(json.dumps(dict(attempts=10,readable=9,observations=o['observations_count'],P1=o['P1'])))
