from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E861_io as io
from tools.E861_verify import check
io.verify();io.assert_launch_permit();a=check(io.BASE+'/run','data/metadata/E861_synthetic_inputs.json');g=io.read('logs/storage_resume_2026_10_03/E861_pipeline_v1_guard.json');start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');permit=io.read(io.BASE+'/launch_permit.json');freeze=io.read('data/metadata/E861_code_freeze.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'] and g['worker_pid']==start['parent_pid'] and freeze['utc']<permit['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc']
paths=list(io.read(io.REG)['bindings'])+list(freeze['bindings'])+[io.REG,'data/metadata/E861_code_freeze.json',io.BASE+'/launch_permit.json']+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/run').rglob('*') if p.is_file()]
for tag in ['OP_E861_freeze_v1','OP_E861_launch_gate_v1','E861_pipeline_v1']:
 gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['storage_events'] and not gg['stop_reason'];paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
inventory=io.read(io.BASE+'/payload_inventory_v3/inventory.json');a['installed_identity_limits']=dict(payload_files=inventory['unique_payload_files'],payload_bytes=inventory['total_payload_bytes'],known_NumPy_Pillow_RECORD_mismatches=30,missing_declared_hashes_by_distribution={p['name']:sum('UNKNOWN_CURRENT_BYTES_ONLY'in x['declared_integrity_status'] for x in p['payloads']) for p in inventory['profiles']},older_Torch_torchvision_profiles_reused=True,cause_UNKNOWN=True,not_full_transitive_OS_DLL_or_publisher_attestation=True)
a.update(utc=io.now(),bindings={p:io.sha(p) for p in sorted(set(paths))},original_independent_final_once=True,no_install_network_openclip_weights_model_native=True);a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
