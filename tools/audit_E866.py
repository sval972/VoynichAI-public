from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E866_io as io
from tools.E866_verify import check
io.verify();io.assert_launch_permit();reg=io.read(io.REG);a=check(io.BASE+'/run');start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/E866_pipeline_v1_guard.json');freeze=io.read('data/metadata/E866_code_freeze.json');permit=io.read(io.BASE+'/launch_permit.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'] and g['worker_pid']==start['parent_pid'] and freeze['utc']<permit['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc']
assert start['source']==reg['source_path'] and start['receipt']==reg['source_receipt'] and a['projection']['original_precheck_replay']==io.read('results/E865/v1/run/05/producer_bytecheck.json')['value']
for p in ['data/raw/external_methods/E865/05/wcwidth-0.2.13-py2.py3-none-any.whl','results/E865/v1/run/05/native_SHA256_launch.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(p).exists(),p
paths=list(reg['bindings'])+list(freeze['bindings'])+[io.REG,'data/metadata/E866_code_freeze.json',io.BASE+'/launch_permit.json']+[p.relative_to(R).as_posix() for folder in [io.BASE+'/run',io.RAW] for p in io.local(folder).rglob('*') if p.is_file()]
for tag in ['OP_E866_freeze_v1','OP_E866_launch_gate_v1','E866_pipeline_v1']:
 gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['storage_events'] and not gg['stop_reason'];paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
a.update(utc=io.now(),bindings={p:io.sha(p) for p in sorted(set(paths))},original_independent_final_once=True,original_E865_negative_and_absences_unchanged=True,no_request_archive_parse_install_model_native=True);a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
