"""E117 fixed Arabic saved-count conditional references with complete per-cell checkpoints."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
from fractions import Fraction
import sys,subprocess,time,math
root=Path.cwd();sys.path.insert(0,str(root));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from src.statistics.conditional_targets import expand,permutation,assign,support,products,fraction_hash,gain,exact_probabilities
from src.statistics.matched_prediction import BoundaryPredictor,evaluate
OUT=root/'results/E117/v1'
VIEWS=['INCLUSIVE','UNMARKED_PARAGRAPHS']
def seed(view,reference,role):
 import hashlib
 return int.from_bytes(hashlib.sha256(f'E117-v1|{view}|{reference}|{role}'.encode()).digest()[:16],'big')

def prepare():
 reg=load('data/metadata/E117_preregistration.json');assert sha(reg['protocol'])==reg['sha256']
 for p,h in reg['inputs'].items():assert sha(p)==h
 assert not OUT.exists();t=subprocess.run([sys.executable,'-m','unittest','tests.test_conditional_targets','tests.test_matched_prediction','-v'],check=True,capture_output=True,text=True);OUT.mkdir(parents=True);(OUT/'inputs').mkdir();(OUT/'tests.txt').write_text(t.stdout+t.stderr,encoding='utf-8')
 for name in VIEWS:
  folder=f'results/E116/v1/{name}'
  rr=[]
  for file in ['models','predictions','scores']:
   selected=[r for r in readgz(folder+'/'+file+'.jsonl.gz') if r['budget']==512 and r['repetition']==0];assert len(selected)==1;rr.append(selected[0])
  m,p,s=rr;training=expand(m['model']);evaluation=p['examples'];check=BoundaryPredictor(training);assert check.snapshot()==m['model'];score,pr=evaluate(check,evaluation);assert score==s['score'] and pr==p['predictions']
  dump(OUT/'inputs'/f'{name}.json',dict(view=name,folder=folder,training=training,evaluation=evaluation,original_model=m,original_predictions=p,original_score=s,support=dict(fit=support(training),evaluation=support(evaluation))))
 paths=['src/statistics/conditional_targets.py','tests/test_conditional_targets.py','tools/run_arabic_references.py']+[p.relative_to(root).as_posix() for p in (OUT/'inputs').iterdir()];dump(OUT/'frozen.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),hashes={p:sha(p) for p in paths}));print('Prepared two fixed views',flush=True)

def run(name):
 out=OUT/name;freeze=load(OUT/'frozen.json')
 for p,h in freeze['hashes'].items():assert sha(p)==h
 if (out/'completed.json').exists():
  for p,h in load(out/'completed.json')['hashes'].items():assert sha(p)==h
  return
 assert not out.exists();out.mkdir();(out/'checkpoints').mkdir();start=time.perf_counter();dump(out/'started.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),freeze_sha256=sha(OUT/'frozen.json')));data=load(OUT/'inputs'/f'{name}.json');train=data['training'];ev=data['evaluation'];base=BoundaryPredictor(train);basep=products(base,ev);records=[];modelrows=[];predrows=[];ratios=[];controls=base.snapshot()['controls'];ycounts=base.snapshot()['outcome_counts'];xcp=Counter((r['x'],tuple(r['c'])) for r in train)
 for rep in range(100):
  fitseed=seed(name,rep,'fit');evseed=seed(name,rep,'evaluation');tp=list(range(len(train))) if not rep else permutation(train,fitseed);ep=list(range(len(ev))) if not rep else permutation(ev,evseed);tr=assign(train,tp);ee=assign(ev,ep);m=BoundaryPredictor(tr);snap=m.snapshot();assert snap['controls']==controls and snap['outcome_counts']==ycounts and m.vocabulary==base.vocabulary;assert Counter((r['x'],tuple(r['c'])) for r in tr)==xcp
  score,pred=evaluate(m,ee);pr=products(m,ee);assert pr['U']==basep['U'] and pr['CTX']==basep['CTX'];ratio=pr['EDGE']/pr['CTX'];ratios.append(ratio);g=gain(ratio,len(ev));assert abs(g-score['gain']['CTX_minus_EDGE'])<1e-11
  for r,p in zip(ee,pred):
   for k,q in exact_probabilities(m,r['y'],r['c'],r['x']).items():assert abs(float(q)-p['probabilities'][k])<1e-12
  assert score['known_boundaries']==data['original_score']['score']['known_boundaries'];records.append(dict(reference=rep,training_order=tp,evaluation_order=ep,training_labels_changed=sum(r['y']!=s['y'] for r,s in zip(train,tr)),evaluation_labels_changed=sum(r['y']!=s['y'] for r,s in zip(ev,ee)),edge_table_changed=snap['edges']!=base.snapshot()['edges'],ratio=[ratio.numerator,ratio.denominator],exact_gain=g,U_product_sha256=fraction_hash(pr['U']),CTX_product_sha256=fraction_hash(pr['CTX']),score=score));modelrows.append(dict(reference=rep,model=snap));predrows.append(dict(reference=rep,examples=ee,predictions=pred))
  dump(out/'checkpoints'/f'reference_{rep:03d}.json',dict(reference=rep,fit_seed=str(fitseed),evaluation_seed=str(evseed),exact_gain=g,ratio_sha256=fraction_hash(ratio)))
 high=sum(r>ratios[0] for r in ratios[1:]);equal=sum(r==ratios[0] for r in ratios[1:]);rank=dict(view=name,n=len(ev),actual_gain=gain(ratios[0],len(ev)),greater=high,equal=equal,rank_numerator=1+high+equal,rank_denominator=100)
 for file,rows in [('references',records),('models',modelrows),('predictions',predrows)]:savegz(out/(file+'.jsonl.gz'),rows)
 dump(out/'rank.json',rank);dump(out/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.perf_counter()-start,hashes={p.relative_to(root).as_posix():sha(p) for p in out.rglob('*') if p.is_file()}));print(name,rank['actual_gain'],rank['rank_numerator'],flush=True)
if __name__=='__main__':prepare() if sys.argv[1]=='prepare' else run(sys.argv[1])
