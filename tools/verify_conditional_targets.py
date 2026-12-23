"""Independent label/index/count/probability replay for E104."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from datetime import datetime,timezone
import sys,random,math,hashlib,statistics,re
root=Path.cwd();sys.path.insert(0,str(root));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
OUT=root/'results/E104/v1';SOURCES=['IT_EVA','IT_STA','ZL_EVA','ZL_STA','LA','EN']
def digest(x):return hashlib.sha256(f'{x.numerator}/{x.denominator}'.encode()).hexdigest()
def bits(r,n):return (math.log2(r.numerator)-math.log2(r.denominator))/n
def permutation(rows,seed):
 bins={c:[i for i,r in enumerate(rows) if tuple(r['c'])==c] for c in sorted({tuple(r['c']) for r in rows})};rng=random.Random(seed);order=list(range(len(rows)))
 for c,ii in bins.items():
  jj=ii.copy();rng.shuffle(jj)
  for dst,src in zip(ii,jj):order[dst]=src
 return order

def score_check(train,ev,ms,ps,score):
 vocab=sorted({r['y'] for r in train});ids={w:i+1 for i,w in enumerate(vocab)};A=len(vocab)+1;N=len(train);y=Counter(ids[r['y']] for r in train);cy=defaultdict(Counter);xy=defaultdict(Counter);endings=set()
 for r in train:cy[tuple(r['c'])][ids[r['y']]]+=1;xy[(r['x'],tuple(r['c']))][ids[r['y']]]+=1;endings.add(r['x'])
 snapshot=dict(vocabulary=vocab,alphabet_with_unknown=A,fitting_examples=N,outcome_counts=[y[i] for i in range(A)],controls=[dict(c=list(c),n=sum(v.values()),outcomes=[[t,n] for t,n in sorted(v.items())]) for c,v in sorted(cy.items())],edges=[dict(x=x,c=list(c),n=sum(v.values()),outcomes=[[t,n] for t,n in sorted(v.items())]) for (x,c),v in sorted(xy.items())],nominal_parameters=dict(U=A-1,CTX_extra=len(cy)*(A-1),EDGE_extra=len(xy)*(A-1)));assert ms==snapshot
 totals={k:[] for k in ['U','CTX','EDGE']};knownbits={k:[] for k in totals};counts=Counter();cache={};products={k:Fraction(1) for k in totals};multiplicity=Counter()
 for r,p in zip(ev,ps):
  c=tuple(r['c']);x=r['x'];t=ids.get(r['y'],0);key=(x,c,t);multiplicity[key]+=1
  if key not in cache:
   u=Fraction(2*y[t]+1,2*N+A);ctx=(cy.get(c,{}).get(t,0)+20*u)/(sum(cy.get(c,{}).values())+20);edge=(xy.get((x,c),{}).get(t,0)+20*ctx)/(sum(xy.get((x,c),{}).values())+20);cache[key]=dict(U=u,CTX=ctx,EDGE=edge)
  assert p['target_id']==t and p['known_target']==(t!=0);counts['known_boundaries']+=t!=0
  flags=dict(unseen_control=c not in cy,unseen_edge_context=(x,c) not in xy,unseen_ending=x not in endings)
  for k,v in flags.items():assert p[k]==v;counts[k]+=v
  for k,q in cache[key].items():
   assert abs(float(q)-p['probabilities'][k])<1e-12;b=-math.log2(float(q));assert abs(b-p['bits'][k])<1e-11;totals[k].append(b)
   if t:knownbits[k].append(b)
 for key,n in multiplicity.items():
  for k,q in cache[key].items():products[k]*=q**n
 n=len(ev);known=counts['known_boundaries'];assert score['boundaries']==n and score['known_boundaries']==known and score['unknown_boundaries']==n-known
 for k,v in counts.items():assert score[k]==v
 for k in totals:
  total=math.fsum(totals[k]);kb=math.fsum(knownbits[k]);assert abs(score['bits'][k]-total)<1e-9 and abs(score['bits_per_boundary'][k]-total/n)<1e-11;assert abs(score['known_bits'][k]-kb)<1e-9
  if known:assert abs(score['known_bits_per_boundary'][k]-kb/known)<1e-11
 for a,b in [('U','CTX'),('U','EDGE'),('CTX','EDGE')]:
  assert abs(score['gain'][a+'_minus_'+b]-(math.fsum(totals[a])-math.fsum(totals[b]))/n)<1e-11
  if known:assert abs(score['known_gain'][a+'_minus_'+b]-(math.fsum(knownbits[a])-math.fsum(knownbits[b]))/known)<1e-11
 return products

def verify(source,fold):
 out=OUT/f'{source}_{fold}';assert not (out/'verification.json').exists();reg=load('data/metadata/E104_preregistration.json');freeze=load(OUT/'frozen.json');start=load(out/'started.json');assert reg['frozen_utc']<freeze['created_utc']<start['created_utc'];assert start['freeze_sha256']==sha(OUT/'frozen.json')
 for p,h in {**reg['input_hashes'],reg['protocol']:reg['sha256'],**freeze['hashes'],**load(out/'completed.json')['hashes']}.items():assert sha(p)==h
 data=load(OUT/'inputs'/f'{source}_{fold}.json');si=SOURCES.index(source);folder=reg['source_folders'][si]
 for file,key in [('models','original_model'),('predictions','original_predictions'),('scores','original_score')]:
  rr=[r for r in readgz(folder+'/'+file+'.jsonl.gz') if r['fold']==fold and r['repetition']==0 and r['budget']==512];assert len(rr)==1 and rr[0]==data[key]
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
  assert r['reference']==m['reference']==p['reference']==rep;seed=1040000+10000*si+1000*fold+10*rep;tp=list(range(len(train))) if not rep else permutation(train,seed);ep=list(range(len(ev))) if not rep else permutation(ev,seed+1);assert tp==r['training_order'] and ep==r['evaluation_order'];tr=[{**x,'y':train[tp[i]]['y']} for i,x in enumerate(train)];ee=[{**x,'y':ev[ep[i]]['y']} for i,x in enumerate(ev)];assert p['examples']==ee
  for original,changed in [(train,tr),(ev,ee)]:assert Counter((tuple(x['c']),x['y']) for x in original)==Counter((tuple(x['c']),x['y']) for x in changed);assert Counter((x['x'],tuple(x['c'])) for x in original)==Counter((x['x'],tuple(x['c'])) for x in changed)
  assert r['training_labels_changed']==sum(x['y']!=y['y'] for x,y in zip(train,tr));assert r['evaluation_labels_changed']==sum(x['y']!=y['y'] for x,y in zip(ev,ee));assert r['edge_table_changed']==(m['model']['edges']!=snap['edges']);assert m['model']['controls']==snap['controls'] and m['model']['outcome_counts']==snap['outcome_counts'] and m['model']['vocabulary']==snap['vocabulary']
  product=score_check(tr,ee,m['model'],p['predictions'],r['score']);ratio=product['EDGE']/product['CTX'];ratios.append(ratio);assert [ratio.numerator,ratio.denominator]==r['ratio'];assert abs(bits(ratio,192)-r['exact_gain'])<1e-12
  if base is None:base=product;assert m['model']==snap;assert abs(r['score']['gain']['CTX_minus_EDGE']-data['original_score']['score']['gain']['CTX_minus_EDGE'])<1e-11
  assert product['U']==base['U'] and product['CTX']==base['CTX'];assert digest(product['U'])==r['U_product_sha256'] and digest(product['CTX'])==r['CTX_product_sha256'];assert r['score']['known_boundaries']==data['original_score']['score']['known_boundaries']
 high=sum(v>ratios[0] for v in ratios[1:]);equal=sum(v==ratios[0] for v in ratios[1:]);assert load(out/'rank.json')==dict(source=source,fold=fold,n=192,actual_gain=bits(ratios[0],192),greater=high,equal=equal,rank_numerator=1+high+equal,rank_denominator=100)
 dump(out/'verification.json',dict(status='pass',verifier_sha256=sha(__file__),fits=100,boundary_predictions=19200,probabilities=57600));print(source,fold,'verified',flush=True)
def final():
 summary=[];folds=[];ns=0
 for source in SOURCES:
  products=[Fraction(1)]*100
  for fold in range(5):
   out=OUT/f'{source}_{fold}';v=load(out/'verification.json');assert v['status']=='pass' and v['verifier_sha256']==sha(__file__);folds.append(load(out/'rank.json'));rows=readgz(out/'references.jsonl.gz')
   for i,r in enumerate(rows):products[i]*=Fraction(*r['ratio'])
  gains=[bits(r,960) for r in products];high=sum(v>products[0] for v in products[1:]);equal=sum(v==products[0] for v in products[1:]);summary.append(dict(source=source,n=960,actual_gain=gains[0],reference_gains=gains[1:],reference_min=min(gains[1:]),reference_max=max(gains[1:]),reference_mean=statistics.mean(gains[1:]),actual_minus_reference_mean=gains[0]-statistics.mean(gains[1:]),greater=high,equal=equal,rank_numerator=1+high+equal,rank_denominator=100,ratio_hashes=[digest(x) for x in products]))
 dump(OUT/'summary.json',summary);dump(OUT/'fold_ranks.json',folds);prior=prior_checks();tests=int(re.search(r'Ran (\d+) tests',(OUT/'tests.txt').read_text()).group(1));dump(OUT/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),prior_unique_hash_checks=len(prior),fits=3000,boundary_predictions=576000,probabilities=1728000,fold_ranks=30,aggregate_ranks=6,tests=tests,main_holdout_used=False));print([{k:r[k] for k in ['source','actual_gain','reference_mean','actual_minus_reference_mean','rank_numerator']} for r in summary],flush=True)
if __name__=='__main__':final() if sys.argv[1]=='final' else verify(sys.argv[1],int(sys.argv[2]))
