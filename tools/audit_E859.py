from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E859_io as io
from tools.E859_verify import check
io.verify();io.assert_launch_permit();reg=io.read(io.REG);a=check(io.BASE+'/run',reg['source_path']);g=io.read('logs/storage_resume_2026_10_03/E859_pipeline_v1_guard.json');start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');permit=io.read(io.BASE+'/launch_permit.json');freeze=io.read('data/metadata/E859_code_freeze.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'] and g['worker_pid']==start['parent_pid'] and freeze['utc']<permit['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc']
paths=list(reg['bindings'])+list(freeze['bindings'])+[io.REG,'data/metadata/E859_code_freeze.json',io.BASE+'/launch_permit.json']+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/run').rglob('*') if p.is_file()]
for tag in ['OP_E859_freeze_v1','OP_E859_launch_gate_v1','E859_pipeline_v1']:
 gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['storage_events'] and not gg['stop_reason'];paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
a.update(utc=io.now(),bindings={p:io.sha(p) for p in sorted(set(paths))},original_independent_final_once=True,no_package_execution_install_network_weights_model_native=True,shared_zlib_SHA_AST_primitives_limit_independence=True);a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
