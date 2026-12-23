"""E104 saved-count conditional references with complete per-cell checkpoints."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
from fractions import Fraction
import sys,subprocess,time,math
root=Path.cwd();sys.path.insert(0,str(root));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.conditional_targets import expand,permutation,assign,support,products,fraction_hash,gain,exact_probabilities
from src.statistics.matched_prediction import BoundaryPredictor,evaluate
OUT=root/'results/E104/v1'
def prepare():
 reg=load('data/metadata/E104_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['input_hashes'].items():assert sha(p)==h
 assert not OUT.exists();t=subprocess.run([sys.executable,'-m','unittest','tests.test_conditional_targets','tests.test_matched_prediction','-v'],check=True,capture_output=True,text=True);OUT.mkdir(parents=True);(OUT/'inputs').mkdir();(OUT/'tests.txt').write_text(t.stdout+t.stderr,encoding='utf-8')
 for si,(name,folder) in enumerate(zip(reg['source_names'],reg['source_folders'])):
  models=readgz(folder+'/models.jsonl.gz');preds=readgz(folder+'/predictions.jsonl.gz');scores=readgz(folder+'/scores.jsonl.gz')
  for fold in range(5):
   ix=[i for i,m in enumerate(models) if m['fold']==fold and m['budget']==512 and m['repetition']==0];assert len(ix)==1;i=ix[0];m,p,s=models[i],preds[i],scores[i];assert all(x['fold']==fold and x['budget']==512 and x['repetition']==0 for x in [m,p,s]);training=expand(m['model']);evaluation=p['examples'];check=BoundaryPredictor(training);assert check.snapshot()==m['model'];score,pr=evaluate(check,evaluation);assert score==s['score'] and pr==p['predictions'];dump(OUT/'inputs'/f'{name}_{fold}.json',dict(source=name,source_index=si,fold=fold,folder=folder,training=training,evaluation=evaluation,original_model=m,original_predictions=p,original_score=s,support=dict(fit=support(training),evaluation=support(evaluation))))
 paths=['src/statistics/conditional_targets.py','tests/test_conditional_targets.py','tools/run_conditional_targets.py']+[p.relative_to(root).as_posix() for p in (OUT/'inputs').iterdir()];dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths}));print('Prepared30 cells',flush=True)
def run(name,fold):
 out=OUT/f'{name}_{fold}';freeze=load(OUT/'frozen.json')
 for p,h in freeze['hashes'].items():assert sha(p)==h
 if (out/'completed.json').exists():
  for p,h in load(out/'completed.json')['hashes'].items():assert sha(p)==h
  return
 assert not out.exists();out.mkdir();start=time.perf_counter();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));data=load(OUT/'inputs'/f'{name}_{fold}.json');train=data['training'];ev=data['evaluation'];base=BoundaryPredictor(train);basep=products(base,ev);records=[];modelrows=[];predrows=[];ratios=[];controls=base.snapshot()['controls'];ycounts=base.snapshot()['outcome_counts'];xcp=Counter((r['x'],tuple(r['c'])) for r in train)
 for rep in range(100):
  seed=1040000+10000*data['source_index']+1000*fold+10*rep;tp=list(range(len(train))) if not rep else permutation(train,seed);ep=list(range(len(ev))) if not rep else permutation(ev,seed+1);tr=assign(train,tp);ee=assign(ev,ep);m=BoundaryPredictor(tr);snap=m.snapshot();assert snap['controls']==controls and snap['outcome_counts']==ycounts and m.vocabulary==base.vocabulary;assert Counter((r['x'],tuple(r['c'])) for r in tr)==xcp
  score,pred=evaluate(m,ee);pr=products(m,ee);assert pr['U']==basep['U'] and pr['CTX']==basep['CTX'];ratio=pr['EDGE']/pr['CTX'];ratios.append(ratio);g=gain(ratio,len(ev));assert abs(g-score['gain']['CTX_minus_EDGE'])<1e-11
  for r,p in zip(ee,pred):
   for k,q in exact_probabilities(m,r['y'],r['c'],r['x']).items():assert abs(float(q)-p['probabilities'][k])<1e-12
  assert score['known_boundaries']==data['original_score']['score']['known_boundaries'];records.append(dict(reference=rep,training_order=tp,evaluation_order=ep,training_labels_changed=sum(r['y']!=s['y'] for r,s in zip(train,tr)),evaluation_labels_changed=sum(r['y']!=s['y'] for r,s in zip(ev,ee)),edge_table_changed=snap['edges']!=base.snapshot()['edges'],ratio=[ratio.numerator,ratio.denominator],exact_gain=g,U_product_sha256=fraction_hash(pr['U']),CTX_product_sha256=fraction_hash(pr['CTX']),score=score));modelrows.append(dict(reference=rep,model=snap));predrows.append(dict(reference=rep,examples=ee,predictions=pred))
 high=sum(r>ratios[0] for r in ratios[1:]);equal=sum(r==ratios[0] for r in ratios[1:]);rank=dict(source=name,fold=fold,n=len(ev),actual_gain=gain(ratios[0],len(ev)),greater=high,equal=equal,rank_numerator=1+high+equal,rank_denominator=100)
 for file,rows in [('references',records),('models',modelrows),('predictions',predrows)]:savegz(out/(file+'.jsonl.gz'),rows)
 dump(out/'rank.json',rank);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.perf_counter()-start,hashes={p.relative_to(root).as_posix():sha(p) for p in out.iterdir() if p.is_file()}));print(name,fold,rank['actual_gain'],rank['rank_numerator'],flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else run(sys.argv[1],int(sys.argv[2]))
