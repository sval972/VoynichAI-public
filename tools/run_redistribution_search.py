"""E082 checkpointed equal-budget null search; frozen selection before evaluation generation."""
import sys,copy,json,gzip,time,subprocess,os,threading,concurrent.futures
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,savegz
from src.statistics.redistribution import redistribute,metrics
from src.statistics.order_collision import bags
from src.models.bag_key_search_v2 import initial_key
from src.models.constrained_type_request import make_request
from src.models.bag_key_search_v3 import validate_request
from src.statistics.separate_passage import VIEWS,make_lexicon
out=ROOT/'results/E082/v1';phase=sys.argv[1]
if phase=='prepare':
 assert not out.exists();reg=load('data/metadata/E082_preregistration.json')
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 out.mkdir(parents=True);m=dict(status='prepared',created_utc=datetime.now(timezone.utc).isoformat(),hashes={**reg['input_hashes'],**{p:sha(p) for p in ['tools/run_redistribution_search.py','src/statistics/redistribution.py','src/statistics/order_collision.py','src/models/bag_key_search_v2.py','src/models/constrained_type_request.py','tests/test_redistribution.py','data/metadata/E082_preregistration.json',reg['protocol']]}},requests={},control_files={},jobs=[],processes=[],main_holdout_used=False)
 for vi,v in enumerate(VIEWS):
  src=readgz(f'results/E071/v1/estimation_{v}.jsonl.gz');original=load(f'results/E071/v1/request_{v}.json');ref=load(f'results/E076/v1/request_U_{v}.json')
  for ci in range(2):
   name=f'{v}_{ci}';rr,order=redistribute(src,82000+100*vi+ci);p=out/f'estimation_{name}.jsonl.gz';savegz(p,rr);op=out/f'estimation_order_{name}.json';dump(op,order);q=copy.deepcopy(original);q['cipher_bags']=bags(rr);q['settings']['steps']=50000;keys=[initial_key(q,s) for s in range(4)];assert keys==ref['initial_keys'];q=make_request(q,initial_keys=keys);validate_request(q);rp=out/f'request_{name}.json';dump(rp,q);m['requests'][rp.relative_to(ROOT).as_posix()]=sha(rp)
   for pp in [p,op]:m['control_files'][pp.relative_to(ROOT).as_posix()]=sha(pp)
   m['jobs'].append(dict(name=name,view=v,view_index=vi,control_index=ci,request=rp.relative_to(ROOT).as_posix()))
 dump(out/'manifest.json',m);print('8 controls prepared;32 starts; synthetic evaluation not generated.',flush=True)
elif phase=='execute':
 m=load(out/'manifest.json');assert m['status'] in ['prepared','running']
 for p,h in {**m['hashes'],**m['requests'],**m['control_files']}.items():assert sha(p)==h
 for r in m['processes']:assert r.get('exit_code')==0 and sha(r['output'])==r['output_sha256'],'Unfinished/failed start needs explicit recovery.'
 m['status']='running';dump(out/'manifest.json',m);lock=threading.Lock();stop=threading.Event();env=os.environ.copy();temp=ROOT/'tmp/E082';temp.mkdir(exist_ok=True);env['TEMP']=env['TMP']=str(temp)
 def runjob(job):
  for start in range(4):
   name=f"{job['name']}_{start}"
   with lock:
    if stop.is_set():return job['name']+' stopped'
    if any(r['name']==name for r in m['processes']):continue
    output=out/f'search_{name}.json.gz';stdout=out/f'{name}.stdout.txt';stderr=out/f'{name}.stderr.txt';assert not any(p.exists() for p in [output,stdout,stderr]);rec=dict(name=name,job=job['name'],start=start,output=output.relative_to(ROOT).as_posix(),timeout_seconds=600);m['processes'].append(rec);dump(out/'manifest.json',m)
   t=time.perf_counter()
   try:
    with stdout.open('wb') as so,stderr.open('wb') as se:p=subprocess.run([sys.executable,'-u',str(ROOT/'tools/key_search_worker_v3.py'),str(ROOT/job['request']),str(output),str(start)],cwd=ROOT,env=env,stdout=so,stderr=se,timeout=600)
    assert p.returncode==0,(name,stderr.read_text(encoding='utf-8'))
    with lock:rec.update(exit_code=0,output_sha256=sha(output),seconds=time.perf_counter()-t);dump(out/'manifest.json',m)
    print(name+' '+stdout.read_text(encoding='utf-8').strip(),flush=True)
   except Exception as e:
    with lock:rec.update(error=repr(e),seconds=time.perf_counter()-t);m['status']='failed';stop.set();dump(out/'manifest.json',m)
    raise
  return job['name']+' complete'
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  futures=[pool.submit(runjob,j) for j in m['jobs']]
  for future in concurrent.futures.as_completed(futures):print(future.result(),flush=True)
 assert len(m['processes'])==32 and not stop.is_set();m['status']='search_complete';dump(out/'manifest.json',m);print('32 starts complete.',flush=True)
elif phase=='freeze':
 m=load(out/'manifest.json');assert m['status']=='search_complete' and not (out/'selected_keys.json').exists();selected=[]
 for job in m['jobs']:
  rr=[]
  for start in range(4):
   p=out/f"search_{job['name']}_{start}.json.gz";r=json.loads(gzip.decompress(p.read_bytes()));rr.append(dict(job=job['name'],view=job['view'],control_index=job['control_index'],start=start,key=r['final_key'],type_hits=r['final_score'],output=p.relative_to(ROOT).as_posix(),sha256=sha(p)))
  selected.append(min(rr,key=lambda r:(-r['type_hits'],r['start'])))
 dump(out/'selected_keys.json',dict(frozen_utc=datetime.now(timezone.utc).isoformat(),rows=selected));print('8 selected null keys frozen.',flush=True)
elif phase=='evaluate':
 assert not (out/'evaluation_started.json').exists();freeze=load(out/'selected_keys.json');m=load(out/'manifest.json');assert m['status']=='search_complete'
 for r in freeze['rows']:assert sha(r['output'])==r['sha256']
 dump(out/'evaluation_started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(out/'selected_keys.json')));natural={r['view']:r['key'] for r in load('results/E076/v1/selected_keys.json')['rows'] if r['arm']=='U'};results=[];predictions=[]
 for job in m['jobs']:
  name=job['name'];v=job['view'];req=load(job['request']);a=req['alphabet'];lex=make_lexicon(req['fit_words']);src_eval=readgz(f'results/E076/v1/evaluation_{v}.jsonl.gz');rr,order=redistribute(src_eval,83000+100*job['view_index']+job['control_index']);savegz(out/f'evaluation_{name}.jsonl.gz',rr);dump(out/f'evaluation_order_{name}.json',order);chosen=next(r for r in freeze['rows'] if r['job']==name);keys=[]
  for start in range(4):
   p=out/f'search_{name}_{start}.json.gz';r=json.loads(gzip.decompress(p.read_bytes()));keys.append(dict(key_source='redistributed',start=start,selected=start==chosen['start'],key=r['final_key'],score=r['final_score']))
  keys.append(dict(key_source='natural',start=None,selected=True,key=natural[v],score=None))
  for c in keys:
   meta={k:c[k] for k in ['key_source','start','selected']}
   for stage in ['estimation','evaluation']:
    orig=readgz(f'results/E071/v1/estimation_{v}.jsonl.gz') if stage=='estimation' else src_eval
    for kind,rows in [('redistributed',readgz(out/f'{stage}_{name}.jsonl.gz')),('natural',orig)]:
     metrics_row,pp=metrics(rows,c['key'],a,lex);header=dict(job=name,view=v,control_index=job['control_index'],**meta,stage=stage,text=kind);results.append(dict(**header,**metrics_row));predictions += [dict(**header,**p) for p in pp]
     if stage=='estimation' and kind=='redistributed' and c['key_source']=='redistributed':assert metrics_row['type_hits']==c['score']
 dump(out/'metrics.json',results);savegz(out/'predictions.jsonl.gz',predictions);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),metric_rows=len(results),prediction_rows=len(predictions),main_holdout_used=False));print([r for r in results if r['selected'] and r['stage']=='evaluation' and ((r['text']=='redistributed' and r['key_source']=='redistributed') or (r['text']=='natural' and r['key_source']=='natural'))],flush=True)
else:raise ValueError(phase)
