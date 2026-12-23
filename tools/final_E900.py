from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E900_io import read,write,sha,local,now,permit,BASE,REG
from tools.E900_check import evaluate
permit();g=read('logs/storage_resume_2026_10_03/OP_E900_pipeline_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason'];pipe=read(BASE+'/pipeline_receipt.json');assert pipe['all_owned_children_ended']and pipe['parent_pid']==g['worker_pid']
v=evaluate(read(REG));f=read('data/metadata/E900_code_freeze.json');paths=list(f['bindings'])+list(read(REG)['source_bindings'])+['data/metadata/E900_code_freeze.json',BASE+'/launch_permit.json',BASE+'/pipeline_receipt.json'];paths +=[p.relative_to(R).as_posix()for folder in ['run','tickets']for p in local(BASE+'/'+folder).rglob('*')if p.is_file()and p.suffix not in ['.pyc','.pyo']]
write(BASE+'/independent_audit.json',dict(utc=now(),P0=v['P0'],P1=v['P1'],evaluation=v,bindings={p:sha(p)for p in sorted(set(paths))},scientific_bit_identity_not_biological_or_semantic_confirmation=True,all_owned_children_ended=True));print('E900 independent replay audit saved without feature values or source paths')
