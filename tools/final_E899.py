from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E899_io import read,write,sha,local,now,permit,BASE
from tools.E899_evaluate import evaluate
permit();g=read('logs/storage_resume_2026_10_03/OP_E899_pipeline_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason']and not g['storage_events']
pipe=read(BASE+'/pipeline_receipt.json');assert pipe['all_children_ended']and all(x['ended']for x in pipe['processes']);acq=read(BASE+'/run/acquisition.json');assert acq['GETs_started']==1
def optional(role):return read(BASE+'/run/'+role+'.json')if local(BASE+'/run/'+role+'.json').is_file()else None
p=optional('producer');q=optional('reference');v=evaluate(acq,p,q,pipe)
if acq['success']:assert sha(acq['entity_path'])==acq['stream_SHA256']
f=read('data/metadata/E899_code_freeze.json');paths=list(f['bindings'])+['data/metadata/E899_code_freeze.json',BASE+'/launch_permit.json',BASE+'/pipeline_receipt.json'];paths +=[p.relative_to(R).as_posix()for p in local(BASE).rglob('*')if p.is_file()and p.suffix not in ['.pyc','.pyo']]
write(BASE+'/independent_audit.json',dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1=v['P1'],evaluation=v,all_owned_children_ended=True,same_HTTP_entity_not_independent_source=True,bindings={p:sha(p)for p in sorted(set(paths))}))
print('E899 independent metadata final saved without source display')
