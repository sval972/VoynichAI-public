from pathlib import Path
import sys,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.research_checkpoint_helpers_scoped_v3 import seal
from tools.E804_reference import payload
read=lambda p:json.loads((R/p).read_text(encoding='utf8'));sha=lambda p:hashlib.sha256((R/p).read_bytes()).hexdigest()
a=read('results/E804/v1/independent_audit.json');assert a['status']=='PASS_SCOPED_WILLIS_ITEM_METADATA_RECORDS' and a['P0']=='PASS_SCOPED_PROVENANCE' and a['checked_bindings']==642 and a['network_starts']==2 and a['entity_bytes']==64945
for p,h in a['bindings'].items():assert sha(p)==h,p
assert read('data/metadata/E804_preregistration.json')['utc']<read('data/metadata/E804_code_freeze.json')['utc']<read('results/E804/v1/run/start.json')['utc']
obs=read('results/E804/v1/manual_metadata_observations.json');assert obs['metadata_read_once_after_terminal_independent_audit'] and obs['characters']==23318 and obs['chunks']==4 and not obs['file_or_original_book_or_rules_read']
p=read('results/E804/v1/catalogue_reading/plan.json');t,why=payload(read('results/E804/v1/run/ledger.json'));assert why is None and ''.join((R/c['path']).read_text(encoding='utf8') for c in p['chunks'])==t and hashlib.sha256(t.encode()).hexdigest()==p['payload_sha256']
assert len(list((R/'results/E804/v1/catalogue_reading').glob('view_*.json')))==4
paths=[p.relative_to(R).as_posix() for p in (R/'data/raw/external_methods/E804').glob('*') if p.is_file()]
tags=['OP_E804_final_audit_v1','E804_read_plan_v1','OP_E804_observations_v1']+[f'E804_metadata_view_{n:03d}_v1' for n in range(4)]
for tag in tags:
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
 for suffix in ['.log','_guard.json']:paths.append('logs/storage_resume_2026_10_03/'+tag+suffix)
x=dict(ordinary_GET_attempts=2,HTTP_responses=2,HTTP_statuses=[200,200],entity_bytes=64945,
 raw_sources=[dict(path=f'data/raw/external_methods/E804/{i:02d}_entity.bin',sha256=sha(f'data/raw/external_methods/E804/{i:02d}_entity.bin')) for i in range(2)],
 source_role='Two distinct primary digitizer item metadata records DEVELOPMENT only',metadata_reading_chunks=4,metadata_reading_characters=23318,
 source_dates=['1602','1638'],PDF_records=2,file_or_original_body_requests=0,PDF_selected_for_acquisition=False,download_URL_constructed=False,
 restriction_flags='MISSING_NOT_PUBLIC_ACCESS_PROOF',rights_fields='ABSENT_NO_RIGHTS_PROOF',physical_copy_or_rules_verified=False,
 fixed_metadata_scope_closed=True,all_owned_children_ended=True,external_review=False,strict_wire_validation_claimed=False)
with (R/'data/metadata/E804_exposure_log.json').open('x',encoding='utf8') as f:json.dump(x,f,indent=2);f.write('\n')
note='E804 CLOSED:two fixed selected Willis item metadata GETs/HTTP200/64945completeJSONbytes; separate1602catalog25744a/imagecount105/20files and1638catalog25746.5/imagecount49/19files. EachPDFrow1, advertised67216752vs34202185bytes/hashes retained. Flags/private/rights missing => accessUNVERIFIED, no file selection/downloadURL/body request.1638note four engraved examplepagesdated1634 remains unread source claim.98controls/13 synthetic function drivers/3 real owned-process cases/642-binding separate audit PASS;4ownedsourcechildrenended/3.5189771sec/guardsclean. Complete23318-char ledger read once/4chunks after terminal audit. FullencoderNOT_READY; next independently register exact file/access/transport/container readiness.'
print(seal('E804','reports/E804_WILLIS_SELECTED_ITEM_METADATA_REPORT.md',note,paths,'Two complete primary item metadata/file inventories only; missing flags do not establish public access or authenticate original book contents',a['bindings']))
