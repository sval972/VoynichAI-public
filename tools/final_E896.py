from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now,permit,BASE
from tools.E896_evaluate import evaluate
permit();g=read('logs/storage_resume_2026_10_03/OP_E896_pipeline_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
pipe=read(BASE+'/pipeline_receipt.json');assert pipe['all_children_ended'] and all(x['ended']for x in pipe['processes'])
acq=read(BASE+'/run/acquisition.json');assert acq['GETs_started']==1
def optional(name):return read(BASE+'/run/'+name+'.json')if local(BASE+'/run/'+name+'.json').is_file()else None
p=optional('producer');q=optional('reference');ev=evaluate(acq,p,q,pipe)
if acq['success']:assert sha(acq['entity_path'])==acq['stream_SHA256']
prior=read('data/metadata/E896_preregistration.json')['known_prior_DOIs'];overlap=[]
if ev['metadata']:
 overlap=[dict(index=x['index'],DOI=x['DOI'])for x in ev['metadata']['records']if isinstance(x['DOI'],str) and x['DOI'].casefold()in [d.casefold()for d in prior]]
f=read('data/metadata/E896_code_freeze.json');paths=list(f['bindings'])+['data/metadata/E896_code_freeze.json',BASE+'/launch_permit.json',BASE+'/pipeline_receipt.json']
paths +=[p.relative_to(R).as_posix()for p in local(BASE+'/run').rglob('*')if p.is_file()]
if local('data/raw/catalogue/E896/entity.bin').is_file():paths+=['data/raw/catalogue/E896/entity.bin']
write(BASE+'/independent_audit.json',dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1=ev['P1'],evaluation=ev,known_prior_DOI_overlap=overlap,all_owned_children_ended=True,same_HTTP_entity_not_independent_source=True,bindings={p:sha(p)for p in sorted(set(paths))}))
print('E896 independent metadata final saved; no source metadata displayed')
