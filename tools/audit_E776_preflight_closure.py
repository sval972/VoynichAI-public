"""Independent failure-record check; no unfinished producer import or source exposure."""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads((R/p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
b={}
for n in ['preregistration','preflight_close_freeze']:
    for p,h in read(f'data/metadata/E776_{n}.json')['bindings'].items():assert sha(p)==h,p;b[p]=h
inv=read('results/E776/v1/preflight_inventory.json');assert inv['assumed_path_exists'] is False and inv['PATH_pdftotext'] is None and inv['native_executables']==['pdfinfo.exe','pdftoppm.exe']
assert inv['child_returncode']==0 and inv['child_ended'] and inv['no_source_view_text_network_or_install'] and inv['metadata_presence_not_import_or_extraction_readiness']
log=(R/'logs/storage_resume_2026_10_03/E776_qualification_v1.log').read_text(encoding='utf-8');assert 'FileNotFoundError: [WinError 2]' in log and "str(pdftext),'-v'" in log
for tag,rc in [('registration',0),('qualification',1),('preflight_inventory',0),('preflight_close_freeze',0)]:
    g=read(f'logs/storage_resume_2026_10_03/E776_{tag}_v1_guard.json');assert g['worker_returncode']==rc and not g['storage_events'] and not g['stop_reason']
assert (R/'results/E776/v1/qualification_paths/occupied.txt').read_bytes()==b'EXCLUSIVE_FIXTURE'
for p in ['results/E776/v1/qualification.json','data/metadata/E776_code_freeze.json','results/E776/v1/manual_notes','results/E776/v1/manual_observations.json','data/metadata/E776_manual_freeze.json','results/E776/v1/text']:assert not (R/p).exists(),p
e=dict(utc=datetime.now(timezone.utc).isoformat(),scope_closed_before_source_exposure=True,manual_repeat_views=0,text_extractions=0,OCR_added=0,network_requests=0,new_native_images=0,native_DCS_CATMuS_protected_body_reads=0,new_distinct_source_pages=0,pristine_evaluation_claimed=False,all_old_sources_records_gates_unchanged=True)
with (R/'data/metadata/E776_exposure_log.json').open('x',encoding='utf-8') as f:json.dump(e,f,indent=2);f.write('\n')
v=dict(utc=datetime.now(timezone.utc).isoformat(),status='PASS_FAILURE_RECORD_PRESERVATION_ONLY',P0='PARTIAL_NO_COMPLETED_QUALIFICATION',P1='NOT_EXECUTED_PRECONDITION_FAILURE',P2='NOT_EXECUTED_PRECONDITION_FAILURE',checked_bindings=len(b),qualification_worker_returncode=1,source_views=0,text_extractions=0,code_freeze_or_successful_qualification_absent=True,missing_tool_scope='Assumed bundled path and current PATH; not system-wide absence',scope_closed=True,producer_imports=False,external_peer_review=False,limits='Preserves exception/runtime inventory/frozen code/absence of source stages, not a completed fixture-pass certificate, source reading or historical error adjudication.')
with (R/'results/E776/v1/preflight_independent_audit.json').open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.write('\n')
print(json.dumps(v))
