"""E072 same estimation data, one fixed schedule-budget intervention."""
import sys,os,json,time,subprocess,gzip,shutil
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump
from src.statistics.separate_passage import VIEWS
OUT=ROOT/'results/E072/v1'
def prepare():
 assert not OUT.exists();reg=load('data/metadata/E072_preregistration.json')
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 OUT.mkdir(parents=True);m=dict(status='preparing',created_utc=datetime.now(timezone.utc).isoformat(),hashes={**reg['input_hashes'],**{p:sha(p) for p in ['tools/run_search_budget.py','src/models/bag_key_search_v2.py','tools/key_search_worker_v2.py','data/metadata/E072_preregistration.json',reg['protocol']]}},requests={},truth_files={},processes=[],main_holdout_used=False)
 for v in VIEWS:
  r=load(f'results/E071/v1/request_{v}.json');assert r['settings']['steps']==5000;r['settings']['steps']=50000;path=OUT/f'request_{v}.json';dump(path,r);m['requests'][path.relative_to(ROOT).as_posix()]=sha(path);src=ROOT/f'results/E071/v1/estimation_{v}.jsonl.gz';target=OUT/src.name;shutil.copyfile(src,target);m['truth_files'][target.relative_to(ROOT).as_posix()]=sha(target)
 src=ROOT/'results/E071/v1/evaluation_keys.json';target=OUT/src.name;shutil.copyfile(src,target);m['truth_files'][target.relative_to(ROOT).as_posix()]=sha(target);m['status']='prepared';dump(OUT/'manifest.json',m);print('Prepared unchanged estimation inputs with50000-step budget.',flush=True)
def execute():
 m=load(OUT/'manifest.json');assert m['status'] in ('prepared','running')
 for p,h in {**m['hashes'],**m['requests'],**m['truth_files']}.items():assert sha(p)==h,p
 for rec in m['processes']:
  assert rec.get('exit_code')==0 and sha(rec['output'])==rec['output_sha256']
 m['status']='running';dump(OUT/'manifest.json',m);env=os.environ.copy();temp=ROOT/'tmp/E072';temp.mkdir(exist_ok=True);env['TEMP']=env['TMP']=str(temp)
 for v in VIEWS:
  for start in range(4):
   name=v+'_'+str(start)
   if any(r['name']==name for r in m['processes']):continue
   output=OUT/('search_'+name+'.json.gz');stdout=OUT/(name+'.stdout.txt');stderr=OUT/(name+'.stderr.txt');assert not output.exists() and not stdout.exists() and not stderr.exists();command=[sys.executable,'-u',str(ROOT/'tools/key_search_worker_v2.py'),str(OUT/('request_'+v+'.json')),str(output),str(start)];rec=dict(name=name,command=command,timeout_seconds=300,output=output.relative_to(ROOT).as_posix());m['processes'].append(rec);dump(OUT/'manifest.json',m);t=time.perf_counter()
   try:
    with stdout.open('wb') as so,stderr.open('wb') as se:p=subprocess.run(command,cwd=ROOT,env=env,stdout=so,stderr=se,timeout=300)
    rec['exit_code']=p.returncode;assert p.returncode==0,(name,stderr.read_text(encoding='utf-8'));rec['output_sha256']=sha(output)
   except Exception as e:
    rec['error']=repr(e);m['status']='failed';raise
   finally:rec['seconds']=time.perf_counter()-t;dump(OUT/'manifest.json',m)
   assert sum(p.stat().st_size for p in OUT.iterdir() if p.is_file())<500_000_000;print(stdout.read_text(encoding='utf-8').strip(),flush=True)
 m['status']='search_complete';dump(OUT/'manifest.json',m);print('All sixteen starts completed.',flush=True)

def freeze():
 m=load(OUT/'manifest.json');assert m['status']=='search_complete' and not (OUT/'selected_keys.json').exists();rows=[]
 for v in VIEWS:
  rr=[json.loads(gzip.decompress((OUT/f'search_{v}_{s}.json.gz').read_bytes())) for s in range(4)];best=min(rr,key=lambda r:(-r['final_score'],r['start']));p=OUT/f"search_{v}_{best['start']}.json.gz";rows.append(dict(view=v,start=best['start'],estimation_hits=best['final_score'],key=best['final_key'],output=p.relative_to(ROOT).as_posix(),sha256=sha(p)))
 dump(OUT/'selected_keys.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),selection_rule='max_estimation_hits_then_min_start',rows=rows));print('Selected keys frozen before evaluation materialization.',flush=True)
if __name__=='__main__':
 assert len(sys.argv)==2 and sys.argv[1] in ('prepare','execute','freeze');dict(prepare=prepare,execute=execute,freeze=freeze)[sys.argv[1]]()
