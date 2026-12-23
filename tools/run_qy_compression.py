from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
import sys,subprocess,math
root=Path.cwd();sys.path.insert(0,str(root))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.qy_compression import QYModel,from_snapshot
NAMES=['CTX','EDGE','YEND','QY'];PAIRS=[('CTX','QY'),('QY','EDGE'),('CTX','YEND'),('QY','YEND'),('CTX','EDGE')]
def summarize(rows):
 out={}
 for partition in ['ALL','KNOWN']:
  rr=[r for r in rows if partition=='ALL' or r['known_target']];n=len(rr);loss={k:math.fsum(r['bits'][k] for r in rr)/n if n else None for k in NAMES};gains={a+'_minus_'+b:math.fsum(r['bits'][a]-r['bits'][b] for r in rr)/n if n else None for a,b in PAIRS};out[partition]=dict(n=n,loss=loss,gains=gains)
 return out
reg=load('data/metadata/E106_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
for p,h in reg['input_hashes'].items():assert sha(p)==h
out=root/'results/E106/v1';assert not out.exists();test=subprocess.run([sys.executable,'-m','unittest','tests.test_qy_compression','tests.test_matched_prediction','-v'],capture_output=True,text=True,check=True);out.mkdir(parents=True);(out/'tests.txt').write_text(test.stdout+test.stderr,encoding='utf-8');dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),registration_sha256=sha('data/metadata/E106_preregistration.json'),code_hashes={p:sha(p) for p in ['src/statistics/qy_compression.py','tests/test_qy_compression.py','tools/run_qy_compression.py','src/statistics/matched_prediction.py']}));maps=load('results/E008/v1/mapping_inventory.json');summary={}
for name,folder in zip(reg['source_names'],reg['source_folders']):
 dest=out/name;dest.mkdir();snapshots=[r for r in readgz(folder+'/models.jsonl.gz') if r['budget']==512];original=[r for r in readgz(folder+'/predictions.jsonl.gz') if r['budget']==512];assert len(original)==len(snapshots)==80;models=[];predictions=[];scores=[];allrows=[];normalizations=0;support=dict(q_absent_fits=0,y_absent_fits=0,unseen_binary_evaluation=0)
 yunit,qunit='y','q'
 if name.endswith('STA'):
  rules=maps[name.split('_')[0]]['scoped_rules'];yy=[r['code'] for r in rules if r['spelling']=='y'];qq=[r['code'] for r in rules if r['spelling']=='q'];assert len(yy)==len(qq)==1;yunit,qunit=yy[0],qq[0]
 for sm,op in zip(snapshots,original):
  assert (sm['fold'],sm['repetition'])==(op['fold'],op['repetition']);key=dict(fold=sm['fold'],repetition=sm['repetition'],budget=512);m=QYModel(from_snapshot(sm['model']),yunit,qunit);assert m.base.snapshot()==sm['model'];models.append({**key,'model':m.snapshot()});support['q_absent_fits']+=m.qid is None;support['y_absent_fits']+=yunit not in m.base.endings;rows=[];seen=set()
  for e,p in zip(op['examples'],op['predictions']):
   probs=m.probabilities(p['target_id'],e['c'],e['x']);b=e['x']==yunit;q=e['y']==qunit;cc=(b,tuple(e['c']))
   for k in ['CTX','EDGE']:assert abs(probs[k]-p['probabilities'][k])<1e-12
   if cc not in seen:
    distributions=[m.probabilities(t,e['c'],e['x']) for t in range(m.base.A)]
    for k in NAMES:assert abs(math.fsum(p[k] for p in distributions)-1)<1e-12
    if m.qid is not None:
     qp=distributions[m.qid];factor=(1-qp['QY'])/(1-qp['CTX'])
     for t,pp in enumerate(distributions):
      if t!=m.qid:assert abs(pp['QY']/pp['CTX']-factor)<1e-11
    seen.add(cc);normalizations+=1
   bits={k:-math.log2(v) for k,v in probs.items()}
   if m.qid is not None:
    qq=m.probabilities(m.qid,e['c'],e['x']);binary_gain=math.log2(qq['QY']/qq['CTX']) if p['target_id']==m.qid else math.log2((1-qq['QY'])/(1-qq['CTX']));assert abs(bits['CTX']-bits['QY']-binary_gain)<1e-12
   support['unseen_binary_evaluation']+=cc not in m.counts;rows.append({**key,**e,'known_target':p['known_target'],'target_id':p['target_id'],'b':b,'q':q,'probabilities':probs,'bits':bits})
  predictions.append({**key,'rows':rows});scores.append({**key,'summary':summarize(rows)});allrows+=rows
 cells=[]
 for partition in ['ALL','KNOWN']:
  rr=[r for r in allrows if partition=='ALL' or r['known_target']]
  for b in [False,True]:
   for q in [False,True]:
    xx=[r for r in rr if r['b']==b and r['q']==q];cells.append(dict(partition=partition,b=b,q=q,n=len(xx),contributions={a+'_minus_'+z:math.fsum(r['bits'][a]-r['bits'][z] for r in xx)/len(rr) for a,z in PAIRS}))
 ss=dict(overall=summarize(allrows),folds={str(f):summarize([r for r in allrows if r['fold']==f]) for f in range(5)},positive_draws={g:sum(s['summary']['ALL']['gains'][g]>0 for s in scores) for g in scores[0]['summary']['ALL']['gains']},support=support,distribution_checks=normalizations,y_unit=yunit,q_unit=qunit)
 for filename,data in [('models',models),('predictions',predictions),('scores',scores)]:savegz(dest/(filename+'.jsonl.gz'),data)
 dump(dest/'cells.json',cells);dump(dest/'summary.json',ss);summary[name]=ss;print(name,ss['overall']['ALL']['gains'],ss['positive_draws'],flush=True)
dump(out/'summary.json',summary);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p.relative_to(root).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}))
