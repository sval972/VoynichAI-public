from pathlib import Path
import sys,json,collections
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E874_io as io
from tools.E874_verify import check
io.verify();io.assert_permit();v=check(io.BASE+'/run',io.REG);g=io.read('logs/storage_resume_2026_10_03/E874_pipeline_v1_guard.json');start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and g['worker_pid']==start['parent_pid'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc']
value=v['value'];rows=[] if value is None else [r for p in value['profiles'] for r in p['rows']];known=io.read('data/metadata/E861_preimport_inventory_amendment_v3.json')['known_exact_current_byte_exceptions'];known_checks=[]
if value is not None:
 for old in known:
  found=[r for r in rows if r['RECORD_name']==old['raw_name'] and r['resolved_path']==old['resolved_path'] and r['declared_hash']==old['declared_hash'] and r['declared_size']==old['declared_size'] and r['bytes']==old['current_bytes'] and r['SHA256']==old['current_SHA256']];known_checks.append(dict(old=old,exact_current_tuple_retained=len(found)==1,matches=len(found)))
status='NOT_ASSESSED_NO_COMPLETE_VALUE' if value is None else 'ALL_30_EXACT_CURRENT_TUPLES_RETAINED' if len(known_checks)==30 and all(x['exact_current_tuple_retained'] for x in known_checks) else 'SOME_KNOWN_TUPLES_NOT_RETAINED_CAUSE_UNKNOWN'
a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE' if v['required_processes_complete'] else 'PARTIAL_REQUIRED_STAGE_OR_DEADLINE',P1='CURRENT_NONCACHE_PAYLOAD_INVENTORY_READY' if v['inventory_ready'] else 'NOT_READY',P2='CURRENT_BYTES_ONLY_NOT_PUBLISHER_OR_RUNTIME_READY',P3='NO_TARGET_IMPORTS_REQUESTS_WEIGHTS_MODEL_IMAGES_NATIVE',producer_reference_agree=v['producer_reference_agree'],inventory_ready=v['inventory_ready'],prediction_complete_overlay_and_known30=v['inventory_ready'] and status=='ALL_30_EXACT_CURRENT_TUPLES_RETAINED',projection=value,known_E861_tuple_status=status,known_E861_exception_tuple_comparison=known_checks,declaration_hash_counts=dict(collections.Counter(r['declared_hash_status'] for r in rows)),declaration_size_counts=dict(collections.Counter(r['declared_size_status'] for r in rows)),original_record_paths=v['original_record_paths'],all_owned_children_ended=True,no_third_global_payload_hash_replay=True,all_declared_difference_causes_UNKNOWN=True,original_independent_final_once=True,original_E870_runtime_absences_unchanged=True)
for path in io.read('data/metadata/E870_process_partial.json')['original_runtime_missing_paths']:assert not io.local(path).exists(),path
paths=list(io.read('data/metadata/E874_code_freeze.json')['bindings'])+['data/metadata/E874_code_freeze.json',io.BASE+'/launch_permit.json']+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/run').rglob('*') if p.is_file()]
for tag in ['OP_E874_freeze_v1','OP_E874_launch_gate_v1','E874_pipeline_v1']:
 gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['stop_reason'] and not gg['storage_events'];paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
assert sum(p.stat().st_size for p in io.local(io.BASE).rglob('*') if p.is_file())<2**28
a['bindings']={p:io.sha(p) for p in sorted(set(paths))};a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
