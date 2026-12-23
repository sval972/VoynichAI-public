"""E076 checkpointed workers, separate arm selection, no evaluation during search."""
import sys,os,json,gzip,time,subprocess,shutil
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump
from src.models.constrained_type_request import make_request
from src.models.bag_key_search_v3 import validate_request
VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];OUT=ROOT/'results/E076/v1'
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E076_preregistration.json')
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 OUT.mkdir(parents=True);m=dict(status='preparing',created_utc=datetime.now(timezone.utc).isoformat(),hashes={**reg['input_hashes'],**{p:sha(p) for p in ['tools/run_constrained_type_search.py','src/models/constrained_type_request.py','src/models/bag_key_search_v3.py','tools/key_search_worker_v3.py','data/metadata/E076_preregistration.json',reg['protocol']]}},requests={},truth_files={},jobs=[],processes=[],main_holdout_used=False)
 for view in VIEWS:
  original=load(f'results/E071/v1/request_{view}.json');original['settings']['steps']=50000;keys=[json.loads(gzip.decompress((ROOT/f'results/E072/v1/search_{view}_{s}.json.gz').read_bytes()))['initial_key'] for s in range(4)];r=make_request(original,initial_keys=keys);validate_request(r);name='U_'+view;p=OUT/f'request_{name}.json';dump(p,r);m['requests'][p.relative_to(ROOT).as_posix()]=sha(p);m['jobs'].append(dict(name=name,arm='U',view=view,branch=None,request=p.relative_to(ROOT).as_posix()))
 sets=next(r for r in load('results/E075/v1/candidate_sets.json') if r['view']=='HE_FINAL')['sets'];assert len(sets)==4;original=load('results/E071/v1/request_HE_FINAL.json');original['settings']['steps']=50000
 for branch,subset in enumerate(sets):
  r=make_request(original,cipher_set=subset,branch=branch);validate_request(r);name=f'C_HE_FINAL_{branch}';p=OUT/f'request_{name}.json';dump(p,r);m['requests'][p.relative_to(ROOT).as_posix()]=sha(p);m['jobs'].append(dict(name=name,arm='C',view='HE_FINAL',branch=branch,request=p.relative_to(ROOT).as_posix()))
 for view in VIEWS:
  src=ROOT/f'results/E071/v1/estimation_{view}.jsonl.gz';target=OUT/src.name;shutil.copyfile(src,target);m['truth_files'][target.relative_to(ROOT).as_posix()]=sha(target)
 src=ROOT/'results/E071/v1/evaluation_keys.json';target=OUT/src.name;shutil.copyfile(src,target);m['truth_files'][target.relative_to(ROOT).as_posix()]=sha(target);m['status']='prepared';dump(OUT/'manifest.json',m);print('Prepared8 requests /32 starts; evaluation interval unopened.',flush=True)
def execute():
 m=load(OUT/'manifest.json');assert m['status'] in ('prepared','running')
 for p,h in {**m['hashes'],**m['requests'],**m['truth_files']}.items():assert sha(p)==h
 for r in m['processes']:assert r.get('exit_code')==0 and sha(r['output'])==r['output_sha256']
 m['status']='running';dump(OUT/'manifest.json',m);env=os.environ.copy();temp=ROOT/'tmp/E076';temp.mkdir(exist_ok=True);env['TEMP']=env['TMP']=str(temp)
 for job in m['jobs']:
  for start in range(4):
   name=f"{job['name']}_{start}"
   if any(r['name']==name for r in m['processes']):continue
   output=OUT/f'search_{name}.json.gz';stdout=OUT/f'{name}.stdout.txt';stderr=OUT/f'{name}.stderr.txt';assert not any(p.exists() for p in [output,stdout,stderr]);command=[sys.executable,'-u',str(ROOT/'tools/key_search_worker_v3.py'),str(ROOT/job['request']),str(output),str(start)];rec=dict(name=name,job=job['name'],start=start,command=command,timeout_seconds=300,output=output.relative_to(ROOT).as_posix());m['processes'].append(rec);dump(OUT/'manifest.json',m);t=time.perf_counter()
   try:
    with stdout.open('wb') as so,stderr.open('wb') as se:p=subprocess.run(command,cwd=ROOT,env=env,stdout=so,stderr=se,timeout=300)
    rec['exit_code']=p.returncode;assert p.returncode==0,(name,stderr.read_text(encoding='utf-8'));rec['output_sha256']=sha(output)
   except Exception as e:rec['error']=repr(e);m['status']='failed';raise
   finally:rec['seconds']=time.perf_counter()-t;dump(OUT/'manifest.json',m)
   assert sum(p.stat().st_size for p in OUT.iterdir() if p.is_file())<500000000;print(name+' '+stdout.read_text(encoding='utf-8').strip(),flush=True)
 m['status']='search_complete';dump(OUT/'manifest.json',m);print('All32 starts complete.',flush=True)
def freeze():
 m=load(OUT/'manifest.json');assert m['status']=='search_complete' and not (OUT/'selected_keys.json').exists();selected=[]
 for arm,view in [('U',v) for v in VIEWS]+[('C','HE_FINAL')]:
  candidates=[]
  for job in m['jobs']:
   if job['arm']!=arm or job['view']!=view:continue
   for start in range(4):
    path=OUT/f"search_{job['name']}_{start}.json.gz";r=json.loads(gzip.decompress(path.read_bytes()));candidates.append(dict(arm=arm,view=view,job=job['name'],branch=job['branch'],start=start,type_hits=r['final_score'],key=r['final_key'],output=path.relative_to(ROOT).as_posix(),sha256=sha(path)))
  selected.append(min(candidates,key=lambda r:(-r['type_hits'],-1 if r['branch'] is None else r['branch'],r['start'])))
 dump(OUT/'selected_keys.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),rows=selected));print('Five arm/view selections frozen before evaluation.',flush=True)
if __name__=='__main__':
 assert len(sys.argv)==2;dict(prepare=prepare,execute=execute,freeze=freeze)[sys.argv[1]]()
