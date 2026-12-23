"""E061 original-module features, source ledger, fixed panels and algebraic decomposition."""
import sys,os,json,time,subprocess,math,traceback
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,sha,dump,readgz,prior_checks
from src.statistics.multiplicity_benchmark import PANELS,summarize
from src.statistics.original_metric_controls import infer_scores,calibrate
from src.statistics.hk_measurement_reference import joint_decomposition
reg=load('data/metadata/E061_preregistration.json');assert sha(reg['protocol'])==reg['sha256'] and sha(reg['prior_seal'])==reg['prior_seal_sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
prior=prior_checks();out=ROOT/'results/E061/v1';runtime=ROOT/'data/interim/E061_runtime';assert not out.exists() and not runtime.exists();out.mkdir(parents=True);runtime.mkdir(parents=True);start=time.perf_counter();paths=['src/statistics/original_metric_controls.py','tests/test_original_metric_controls.py','tools/hk_control_probe.pl','tools/run_original_metric_controls.py'];dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths},prior_unique_hash_checks=len(prior),native_text_accessed=False));old=readgz('results/E055/v1/selected_blocks.jsonl.gz');new=readgz('results/E057/v1/selected_blocks.jsonl.gz');cases={};queries={}
for view in sorted({s['view'] for s in old}):
 blocks=[b for s in old if s['view']==view and s['role']=='fit' for b in s['blocks']];cases['FIT|'+view]=dict(view=view,words=[w for b in blocks for w in b['words']],token_ids=[i for b in blocks for i in b['token_ids']],role='fit')
for batch,source in [('B055',old),('B057',new)]:
 for s in source:
  if s['role']=='fit':continue
  for b in s['blocks']:
   key=f"{batch}|{s['view']}|{s['book']}|{b['index']}";queries[key]=dict(batch=batch,view=s['view'],truth=s['candidate'],book=s['book'],role=s['role'],block=b['index']);cases[key]=dict(**queries[key],words=b['words'],token_ids=b['token_ids'])
request=dict(cases=[],pairs=[]);ledger=[]
for index,(key,c) in enumerate(cases.items()):
 p=runtime/f'input_{index:03d}.txt';raw=(' '.join(c['words'])+'\n').encode('utf-8');p.write_bytes(raw);request['cases'].append(dict(id=key,path=p.as_posix()));ledger.append(dict(id=key,path=p.relative_to(ROOT).as_posix(),sha256=sha(p),role=c['role'],view=c['view'],tokens=len(c['words']),characters=sum(map(len,c['words'])),long_excluded=[dict(token_id=i,word=w,length=len(w)) for i,w in zip(c['token_ids'],c['words']) if len(w)>50]))
pairs={}
for panel,views in PANELS.items():
 for qid,q in queries.items():
  if q['view']!=views[q['truth']]:continue
  for view in views.values():
   key=qid+'>>'+view;pairs[key]=dict(id=key,query=qid,candidate='FIT|'+view)
request['pairs']=[pairs[k] for k in sorted(pairs)];dump(out/'input_ledger.json',ledger);dump(runtime/'request.json',request);tmp=runtime/'tmp';tmp.mkdir();env=os.environ.copy();env.update(PERL_HASH_SEED='0',PERL_PERTURB_KEYS='0',TMPDIR=str(tmp),TEMP=str(tmp),TMP=str(tmp));args=[reg['perl'],'-I',(ROOT/'data/interim/E060_runtime').as_posix(),(ROOT/'tools/hk_control_probe.pl').as_posix(),(runtime/'request.json').as_posix()]
try:
 tick=time.perf_counter();p=subprocess.run(args,cwd=runtime,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60);(out/'module.stdout').write_bytes(p.stdout);(out/'module.stderr').write_bytes(p.stderr);dump(out/'process.json',dict(args=args,returncode=p.returncode,seconds=time.perf_counter()-tick,stdout_sha256=sha(out/'module.stdout'),stderr_sha256=sha(out/'module.stderr')));assert p.returncode==0,p.stderr;module=json.loads(p.stdout.decode('utf-8'));dump(out/'module_results.json',module);decompositions={}
 for key,pair in pairs.items():
  a=module['features'][pair['query']]['pattern'];b=module['features'][pair['candidate']]['pattern'];assert a and b;d=joint_decomposition(a,b);original=module['distances'][key]['pattern'];length=-math.log(d['length_coefficient']) if d['length_coefficient'] else 'inf';conditional=(-math.log(d['joint_coefficient']/d['length_coefficient']) if d['joint_coefficient'] else 'inf') if d['length_coefficient'] else None;decompositions[key]=dict(original_distance=original,length_distance=length,conditional_distance=conditional,**d)
 dump(out/'decompositions.json',decompositions);configs={}
 for batch in ['B055','B057']:
  for panel,views in PANELS.items():
   for method in ['ORIGINAL_PATTERN','ORIGINAL_FREQUENCY','LENGTH_ONLY']:
    rows=[]
    for qid,q in sorted(queries.items()):
     if q['batch']!=batch or q['view']!=views[q['truth']]:continue
     ds={}
     for lang,view in views.items():
      key=qid+'>>'+view;ds[lang]=decompositions[key]['length_distance'] if method=='LENGTH_ONLY' else module['distances'][key]['pattern' if method=='ORIGINAL_PATTERN' else 'frequency']
     rows.append(dict(query_id=qid,truth=q['truth'],book=q['book'],role=q['role'],block=q['block'],closed=infer_scores(ds),absent=infer_scores({k:v for k,v in ds.items() if k!=q['truth']})))
    cr=[r for r in rows if r['role']=='calibration'];er=[r for r in rows if r['role']=='evaluation'];cal=calibrate(cr);key=batch+'|'+panel+'|'+method;configs[key]=dict(batch=batch,panel=panel,method=method,calibration=cal,calibration_summary=summarize(cr,cal),evaluation_summary=summarize(er,cal),by_language={l:summarize([r for r in er if r['truth']==l],cal) for l in views},by_book={b:summarize([r for r in er if r['book']==b],cal) for b in ['NUM','DEU']},rows=rows);print(key,'cal',configs[key]['calibration_summary']['unique_correct'],'eval',configs[key]['evaluation_summary']['unique_correct'],'gate',cal['pass_gate'],flush=True)
 agreement=[]
 for batch in ['B055','B057']:
  for panel in PANELS:
   for role in ['calibration','evaluation']:
    a={r['query_id']:r for r in configs[batch+'|'+panel+'|ORIGINAL_PATTERN']['rows'] if r['role']==role};b={r['query_id']:r for r in configs[batch+'|'+panel+'|LENGTH_ONLY']['rows'] if r['role']==role};agreement.append(dict(batch=batch,panel=panel,role=role,queries=len(a),same_unique=sum(a[k]['closed']['prediction'] is not None and a[k]['closed']['prediction']==b[k]['closed']['prediction'] for k in a),both_unresolved=sum(a[k]['closed']['prediction'] is None and b[k]['closed']['prediction'] is None for k in a),different_or_one_unresolved=[k for k in a if a[k]['closed']['prediction']!=b[k]['closed']['prediction']]))
 cache=[p.relative_to(ROOT).as_posix() for p in runtime.iterdir() if p.is_file()];dump(out/'runtime_manifest.json',dict(hashes={p:sha(p) for p in cache},original_module_sha256=sha('data/interim/E060_runtime/ProbDist.pm')));dump(out/'results.json',dict(status='complete_pending_independent_verification',configurations=configs,pattern_length_agreement=agreement,elapsed_seconds=time.perf_counter()-start,original_module_features=len(module['features']),original_distance_pairs=len(pairs),native_text_accessed=False,original_dataset_replication=False,adaptive_previously_exposed_batches=True))
except Exception:dump(out/'failure.json',dict(traceback=traceback.format_exc()));raise
