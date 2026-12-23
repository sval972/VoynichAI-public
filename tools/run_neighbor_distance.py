from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess,math
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.run_development_models import get_views
from src.statistics.window_benchmark import windows,digest
from src.corpus.atomic_units import UnitMap
from src.statistics.matched_prediction import BoundaryPredictor,examples
from src.statistics.neighbor_distance import lag_examples,NeighborPredictor,MODELS,flag
PAIRS=[('CTX','A'),('R','A'),('CTX','R'),('CTX','AR'),('A','AR'),('R','AR')]
def summarize(rows):
 ss={}
 for part in ['ALL','KNOWN']:
  rr=[r for r in rows if part=='ALL' or r['known_target']];n=len(rr);ss[part]=dict(n=n,loss={m:math.fsum(r['bits'][m] for r in rr)/n if n else None for m in MODELS},gains={a+'_minus_'+b:math.fsum(r['bits'][a]-r['bits'][b] for r in rr)/n if n else None for a,b in PAIRS})
 return ss
reg=load('data/metadata/E107_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
OUT=root/'results/E107/v1';assert not OUT.exists();cp=subprocess.run([sys.executable,'-m','unittest','tests.test_neighbor_distance','tests.test_matched_prediction','tests.test_qy_compression','-v'],capture_output=True,text=True,check=True);OUT.mkdir(parents=True);(OUT/'tests.txt').write_text(cp.stdout+cp.stderr,encoding='utf-8');dump(OUT/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E107_preregistration.json'),code_hashes={p:sha(p) for p in ['src/statistics/neighbor_distance.py','tests/test_neighbor_distance.py','tools/run_neighbor_distance.py','src/statistics/matched_prediction.py']}));views=get_views();summary={};exposure={}
for name,folder in zip(reg['source_names'],reg['source_folders']):
 witness,unit=name.split('_');key=witness+'|strict-v1';records=views[key];assert all(r['split']=='train' for r in records);pool,support,fingerprint=windows([dict(segment_id=r['locus_id'],group_id=r['folio_group'],content=r['tokens']) for r in records]);oldfamily=f'results/E015/v1/{witness}_strict-v1';assert fingerprint==load(oldfamily+'/family.json')['fingerprint'];public=[{k:v for k,v in w.items() if k!='content'}|{'content_sha256':digest(w['content'])} for w in pool];assert public==readgz(oldfamily+'/candidate_windows.jsonl.gz');fdir=f'results/E017/v1/{witness}_strict-v1';draws=readgz(fdir+'/draws.jsonl.gz');folds=load(fdir+'/folds.json');foldmeta=load('data/metadata/E005_development_folds.json')['folds'];assert all(foldmeta[g]==f for g,f in folds.items());mapper=UnitMap.read(root/'data/raw/E008_sources'/('STA-EvaT_def.bit' if witness=='IT' else 'STA-Eva_def.bit'));yunit,qunit=('y','q') if unit=='EVA' else (next(r.code for r in mapper.rules if r.spelling=='y'),next(r.code for r in mapper.rules if r.spelling=='q'))
 for row in pool:
  row['units']=[list(t) if unit=='EVA' else mapper.encode(t)[0] for t in row['content']]
  assert all((''.join(u) if unit=='EVA' else mapper.decode(u))==t for t,u in zip(row['content'],row['units']))
 dest=OUT/name;dest.mkdir();savegz(dest/'pool.jsonl.gz',pool);savegz(dest/'draws.jsonl.gz',draws);originalmodels=[r for r in readgz(folder+'/models.jsonl.gz') if r['budget']==512];originalpred=[r for r in readgz(folder+'/predictions.jsonl.gz') if r['budget']==512];assert len(draws)==len(originalmodels)==len(originalpred)==80;models=[];predictions=[];scores=[];allrows=[];alltraining=[];support=dict(q_absent_fits=0,unseen_cells={m:0 for m in MODELS[1:]});checks=0
 for d,om,op in zip(draws,originalmodels,originalpred):
  kk=dict(fold=d['fold'],repetition=d['repetition'],budget=512);assert (om['fold'],om['repetition'])==(op['fold'],op['repetition'])==(d['fold'],d['repetition']);train=[pool[i]['units'] for i in d['fitting_512']];ev=[pool[i]['units'] for i in d['evaluation']];fg={pool[i]['group_id'] for i in d['fitting_512']};eg={pool[i]['group_id'] for i in d['evaluation']};assert not fg&eg and all(folds[g]!=d['fold'] for g in fg) and all(folds[g]==d['fold'] for g in eg);assert BoundaryPredictor(examples(train)).snapshot()==om['model'];assert digest(examples(ev))==digest(op['examples']);tr=lag_examples(train,yunit);ee=lag_examples(ev,yunit);assert len(tr)==1024 and len(ee)==128;m=NeighborPredictor(tr,qunit);models.append({**kk,'model':m.snapshot()});alltraining.append({**kk,'rows':tr});support['q_absent_fits']+=m.qid is None;seen=set();rows=[]
  for e in ee:
   t=m.base.ids.get(e['y'],0);pp=m.probabilities(t,e);cc=(tuple(e['c']),e['a'],e['r'])
   if cc not in seen:
    allp=[m.probabilities(t,e) for t in range(m.base.A)]
    for model in MODELS:assert abs(math.fsum(p[model] for p in allp)-1)<1e-12
    if m.qid is not None:
     qp=allp[m.qid]
     for tt,p in enumerate(allp):
      if tt!=m.qid:
       for model in MODELS[1:]:assert abs(p[model]/p['CTX']-(1-qp[model])/(1-qp['CTX']))<1e-11
    seen.add(cc);checks+=1
   for model in MODELS[1:]:support['unseen_cells'][model]+=(tuple(e['c']),flag(e,model)) not in m.cells[model]
   rows.append({**kk,**e,'target_id':t,'known_target':t!=0,'probabilities':pp,'bits':{model:-math.log2(v) for model,v in pp.items()}})
  predictions.append({**kk,'rows':rows});scores.append({**kk,'summary':summarize(rows)});allrows+=rows
 ss=dict(overall=summarize(allrows),folds={str(f):summarize([r for r in allrows if r['fold']==f]) for f in range(5)},positive_draws={a+'_minus_'+b:sum(s['summary']['ALL']['gains'][a+'_minus_'+b]>0 for s in scores) for a,b in PAIRS},support=support,distribution_checks=checks,y_unit=yunit,q_unit=qunit,pool_fingerprint=fingerprint,pool_windows=len(pool));summary[name]=ss
 for filename,data in [('training',alltraining),('models',models),('predictions',predictions),('scores',scores)]:savegz(dest/(filename+'.jsonl.gz'),data)
 dump(dest/'summary.json',ss);exposure[name]=dict(folio_groups=sorted({r['group_id'] for r in pool}),source_split='train',policy='strict-v1',unit=unit,feature='ending one/two words before targets at window indices2,3',draws=80,fitting_boundaries_per_draw=1024,evaluation_boundaries_per_draw=128);print(name,ss['overall']['ALL']['gains'],flush=True)
dump(OUT/'summary.json',summary);dump(OUT/'exposure.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),main_holdout_used=False,sources=exposure));dump(OUT/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p.relative_to(root).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file()}))
