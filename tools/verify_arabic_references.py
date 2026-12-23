"""E117 independent replay; rational scorer retained unchanged from E104 verifier."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
import sys,random,math,hashlib,statistics,re
root=Path.cwd();sys.path.insert(0,str(root));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_conditional_targets import score_check,permutation,digest,bits
OUT=root/'results/E117/v1';SOURCES=['INCLUSIVE','UNMARKED_PARAGRAPHS']
def seed(view,reference,role):return int.from_bytes(hashlib.sha256(f'E117-v1|{view}|{reference}|{role}'.encode()).digest()[:16],'big')
def verify(source):
 out=OUT/source;assert not (out/'verification.json').exists();reg=load('data/metadata/E117_preregistration.json');freeze=load(OUT/'frozen.json');start=load(out/'started.json');assert reg['frozen_utc']<freeze['created_utc']<start['created_utc'];assert start['freeze_sha256']==sha(OUT/'frozen.json')
 for p,h in {**reg['inputs'],reg['protocol']:reg['sha256'],**freeze['hashes'],**load(out/'completed.json')['hashes']}.items():assert sha(p)==h
 data=load(OUT/'inputs'/f'{source}.json');folder=f'results/E116/v1/{source}'
 for file,key in [('models','original_model'),('predictions','original_predictions'),('scores','original_score')]:
  rr=[r for r in readgz(folder+'/'+file+'.jsonl.gz') if r['repetition']==0 and r['budget']==512];assert len(rr)==1 and rr[0]==data[key]
 snap=data['original_model']['model'];train=[]
 for edge in snap['edges']:
  for t,n in edge['outcomes']:
   for _ in range(n):train.append(dict(x=edge['x'],c=edge['c'],y=snap['vocabulary'][t-1]))
 ev=data['original_predictions']['examples'];assert train==data['training'] and ev==data['evaluation'];assert len(train)==1536 and len(ev)==192
 for label,rr in [('fit',train),('evaluation',ev)]:
  cells=defaultdict(list)
  for r in rr:cells[tuple(r['c'])].append(r)
  my=[q for q in cells.values() if len({r['y'] for r in q})>1];mxy=[q for q in my if len({r['x'] for r in q})>1];expected=dict(rows=len(rr),cells=len(cells),multiple_y_cells=len(my),multiple_y_rows=sum(map(len,my)),multiple_x_y_cells=len(mxy),multiple_x_y_rows=sum(map(len,mxy)));assert expected==data['support'][label]
 refs=readgz(out/'references.jsonl.gz');models=readgz(out/'models.jsonl.gz');preds=readgz(out/'predictions.jsonl.gz');assert len(refs)==len(models)==len(preds)==100;ratios=[];base=None
 for rep,(r,m,p) in enumerate(zip(refs,models,preds)):
  assert r['reference']==m['reference']==p['reference']==rep;fitseed=seed(source,rep,'fit');evseed=seed(source,rep,'evaluation');tp=list(range(len(train))) if not rep else permutation(train,fitseed);ep=list(range(len(ev))) if not rep else permutation(ev,evseed);assert tp==r['training_order'] and ep==r['evaluation_order'];tr=[{**x,'y':train[tp[i]]['y']} for i,x in enumerate(train)];ee=[{**x,'y':ev[ep[i]]['y']} for i,x in enumerate(ev)];assert p['examples']==ee
  for original,changed in [(train,tr),(ev,ee)]:assert Counter((tuple(x['c']),x['y']) for x in original)==Counter((tuple(x['c']),x['y']) for x in changed);assert Counter((x['x'],tuple(x['c'])) for x in original)==Counter((x['x'],tuple(x['c'])) for x in changed)
  assert r['training_labels_changed']==sum(x['y']!=y['y'] for x,y in zip(train,tr));assert r['evaluation_labels_changed']==sum(x['y']!=y['y'] for x,y in zip(ev,ee));assert r['edge_table_changed']==(m['model']['edges']!=snap['edges']);assert m['model']['controls']==snap['controls'] and m['model']['outcome_counts']==snap['outcome_counts'] and m['model']['vocabulary']==snap['vocabulary']
  product=score_check(tr,ee,m['model'],p['predictions'],r['score']);ratio=product['EDGE']/product['CTX'];ratios.append(ratio);assert [ratio.numerator,ratio.denominator]==r['ratio'];assert abs(bits(ratio,192)-r['exact_gain'])<1e-12
  if base is None:base=product;assert m['model']==snap;assert abs(r['score']['gain']['CTX_minus_EDGE']-data['original_score']['score']['gain']['CTX_minus_EDGE'])<1e-11
  assert product['U']==base['U'] and product['CTX']==base['CTX'];assert digest(product['U'])==r['U_product_sha256'] and digest(product['CTX'])==r['CTX_product_sha256'];assert r['score']['known_boundaries']==data['original_score']['score']['known_boundaries']
  cp=load(out/'checkpoints'/f'reference_{rep:03d}.json');assert cp==dict(reference=rep,fit_seed=str(fitseed),evaluation_seed=str(evseed),exact_gain=bits(ratio,192),ratio_sha256=digest(ratio))
 high=sum(v>ratios[0] for v in ratios[1:]);equal=sum(v==ratios[0] for v in ratios[1:]);assert load(out/'rank.json')==dict(view=source,n=192,actual_gain=bits(ratios[0],192),greater=high,equal=equal,rank_numerator=1+high+equal,rank_denominator=100)
 dump(out/'verification.json',dict(status='pass',verifier_sha256=sha(__file__),fits=100,boundary_predictions=19200,probabilities=57600));print(source,'verified',flush=True)
def final():
 rows=[]
 for view in SOURCES:
  verify(view)
  refs=readgz(OUT/view/'references.jsonl.gz');actual=refs[0]['exact_gain'];g=[r['exact_gain'] for r in refs[1:]];row=dict(view=view,actual_gain=actual,reference_mean=statistics.mean(g),actual_minus_reference_mean=actual-statistics.mean(g),reference_min=min(g),reference_max=max(g),prediction_pass=actual>statistics.mean(g),rank=load(OUT/view/'rank.json'),support=load(OUT/'inputs'/f'{view}.json')['support'],changed_training_range=[min(r['training_labels_changed'] for r in refs[1:]),max(r['training_labels_changed'] for r in refs[1:])],changed_evaluation_range=[min(r['evaluation_labels_changed'] for r in refs[1:]),max(r['evaluation_labels_changed'] for r in refs[1:])],changed_tables=sum(r['edge_table_changed'] for r in refs[1:]));rows.append(row)
 dump(OUT/'summary.json',rows);prior=prior_checks();tests=int(re.search(r'Ran (\d+) tests',(OUT/'tests.txt').read_text()).group(1));dump(OUT/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),independent_scorer_sha256=sha('tools/verify_conditional_targets.py'),prior_unique_hash_checks=len(prior),fits=200,boundary_predictions=38400,probabilities=115200,exact_ranks=2,tests=tests,main_holdout_used=False,new_book_exposure=False));print(rows,flush=True)
if __name__=='__main__':final()
