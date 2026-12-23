"""Metadata-only known-repeat registration after completed-source history review."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
R=Path(__file__).resolve().parents[1];read=lambda p:json.loads((R/p).read_text(encoding='utf8'));sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest();now=lambda:datetime.now(timezone.utc).isoformat()
def write(p,x):
    with (R/p).open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
h='logs/source_history_lookups/E818_table_v1.json';assert read(h)['metadata_only']
prior='results/E816/v1/observations/98_observation.json';o=read(prior);assert o['view_status']=='COMPLETE'
row={k:o[k] for k in ['PDF_page','path','sha256','pixels']};assert row['PDF_page']==98 and row['pixels']==[1448,2428]
evidence=['reports/E816_WILLIS_1602_RULE_READINESS_REPORT.md','reports/E817_WILLIS_FIVE_SECRET_RULES_REPORT.md',prior,'results/E817/v1/observations/97_observation.json','data/metadata/E816_exposure_log.json','data/metadata/E817_exposure_log.json','results/E815/report_artifact_manifest.json','results/E816/report_artifact_manifest.json','results/E817/report_artifact_manifest.json']
m='logs/source_history_lookups/E818_manual_history_v1.json';write(m,dict(utc=now(),completed_entries_reviewed=['E816','E817','E815limits','E813limits'],known_repeat_PDF98=True,prior_successful_views_of98=1,proposed_repeat_views=1,new_distinct_pages=0,combined_prior=dict(acquisitions=1,successful_distinct=24,attempted_distinct=25,view_events=25,truncated_unread=[4]),physical_copy_collation='UNKNOWN',prior_machine_exposure_not_pristine=True,bounded_unmatched_not_novelty=True,evidence_hashes={p:sha(p) for p in evidence}))
p='experiments/E818_WILLIS_PLANET_TABLE_TRANSCRIPTION_PROTOCOL.md';write('data/metadata/E818_preregistration.json',dict(utc=now(),before_implementation_newdecode_or_repeat=True,source_path='data/raw/external_methods/E814/01_entity.bin',source_sha256='650f47ec6d81942beb35be55ea5a534ff7872601453a11d2d58843b450f4aced',source_bytes=67216752,image=row,DPI=216,prior_complete_visual_views=1,permitted_new_repeat_views=1,bindings={x:sha(x) for x in [p,m,h,'tools/prepare_E818_registration.py']}))
for path in ['EXPERIMENTS.md','HYPOTHESES.md','experiments/ROADMAP.md']:
    f=R/path;s=f.read_text(encoding='utf8');s+='\n## E818\n\nREGISTERED beforeimplementation/newdecode/repeatedview:one deliberate known-development fullPNG98repeat216dpi,77literal tablecells(7planet columns/11rows), exactuncertainty/alignment/schema andindependentrecordgates. Based on E817PDF97twofivewayselector rule; no physicalslot/encoder/native claim or blind/independent witness. Prior98viewE816once, zero newdistinct; freshhashlookup+completedhistory reviewed. No crop/rotation/OCR/rerender/rescue. [Protocol]('+('../' if path.startswith('experiments/') else '')+p+').\n';f.write_bytes(s.encode('utf8'))
print('E818 registered:one known repeat/77cells/no source body read.')
