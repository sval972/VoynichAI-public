from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E850_io as io
from tools.E850_verify_v3 import check
io.verify();reg=io.read('data/metadata/E850_preregistration.json');freeze=io.read('data/metadata/E850_code_freeze.json');bindings={**reg['bindings'],**freeze['bindings']};q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['qualified_version']=='v4_NATIVE_CERTUTIL_SIZE_REFUSAL_NESTED_READER' and q['real_external_GETs']==0
for tag in ['E850_registration_v1','E850_hash_amendment_v2','E850_empty_refusal_amendment_v3','E850_qualification_v4','E850_freeze_v1','E850_pipeline_v1']:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
 for suffix in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suffix;bindings[p]=io.sha(p)
start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/E850_pipeline_v1_guard.json');assert freeze['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_pid']==start['parent_pid']
permission=io.read('data/metadata/E850_network_permission.json');assert permission['sandbox_permissions']=='require_escalated' and permission['trusted_tool_call_not_independent_cryptographic_or_human_proof'] and permission['no_document_parse_text_pixels_model_or_native_authorized']
value=check(io.BASE+'/run',io.RAW)
for folder in [io.BASE+'/run',io.RAW]:
 for p in io.local(folder).rglob('*'):
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
bindings['data/metadata/E850_network_permission.json']=io.sha('data/metadata/E850_network_permission.json')
io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),**value,checked_bindings=len(bindings),bindings=bindings,independent_method='native certutil -hashfile; v2 helper/v3 early-refusal worker/v4 qualified recorder',source_metadata_checksums_not_external_oracle=True,strict_wire_framing_not_proved=True,no_document_parse_text_or_pixel_review=True,external_review=False));print(json.dumps(dict(P0=value['P0'],P1=value['P1'],GET_intents_started=value['GET_intents_started'],checked_bindings=len(bindings))))
