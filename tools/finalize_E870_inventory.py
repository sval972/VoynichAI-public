from pathlib import Path
import sys,json,collections
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E870_inventory_io as io
from tools.E870_inventory_verify import check
io.verify_release();io.assert_permit();a=check(io.BASE+'/payload_inventory',io.REG);g=io.read('logs/storage_resume_2026_10_03/E870_inventory_pipeline_v1_guard.json');start=io.read(io.BASE+'/payload_inventory/start.json');end=io.read(io.BASE+'/payload_inventory/summary.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and g['worker_pid']==start['parent_pid'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc']
rows=[] if a['value']is None else [r for p in a['value']['profiles'] for r in p['rows']];known=io.read('data/metadata/E861_preimport_inventory_amendment_v3.json')['known_exact_current_byte_exceptions'];known_checks=[]
for old in known:
 found=[r for r in rows if r['RECORD_name']==old['raw_name'] and r['resolved_path']==old['resolved_path'] and r['declared_hash']==old['declared_hash'] and r['declared_size']==old['declared_size'] and r['bytes']==old['current_bytes'] and r['SHA256']==old['current_SHA256']];known_checks.append(dict(old=old,exact_current_tuple_retained=len(found)==1,matches=len(found)))
a.update(utc=io.now(),known_E861_exception_tuple_comparison=known_checks,all_30_known_E861_tuples_retained=all(x['exact_current_tuple_retained'] for x in known_checks),declaration_hash_counts=dict(collections.Counter(r['declared_hash_status'] for r in rows)),declaration_size_counts=dict(collections.Counter(r['declared_size_status'] for r in rows)),not_publisher_integrity_or_security_attestation=True,all_differences_cause_UNKNOWN=True,no_target_imports=True)
paths=list(io.read('data/metadata/E870_inventory_code_freeze.json')['bindings'])+['data/metadata/E870_inventory_code_freeze.json',io.BASE+'/inventory_launch_permit.json']+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/payload_inventory').rglob('*') if p.is_file()]
for tag in ['OP_E870_inventory_freeze_v1','OP_E870_inventory_launch_gate_v1','E870_inventory_pipeline_v1']:
 gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['stop_reason'] and not gg['storage_events'];paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
a['bindings']={p:io.sha(p) for p in sorted(set(paths))};assert sum(p.stat().st_size for p in io.local(io.BASE).rglob('*') if p.is_file())<2**28
io.write(io.BASE+'/inventory_final.json',a);print(json.dumps(dict(status='INVENTORY_READY' if a['inventory_ready'] else 'INVENTORY_NOT_READY',producer_reference_agree=a['producer_reference_agree'],no_third_global_payload_hash_replay=True)))
