"""Independent reconstruction of E098 synthetic slots, exact paths and ranks."""
import sys,json,gzip,random,statistics,math
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_selected_key_order import get_state,rational_hash,score
from src.models.context_path_reference import decoder
OUT=ROOT/'results/E098/v1';VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED'];ARMS=['NATURAL','NULL0','NULL1'];FAMILIES=['ALL','LENGTH']
def source(view,arm):
 natural=readgz(f'results/E076/v1/evaluation_{view}.jsonl.gz');raw=natural if arm=='NATURAL' else readgz(f'results/E082/v1/evaluation_{view}_{arm[-1]}.jsonl.gz');assert len(raw)==len(natural)==2000
 if arm!='NATURAL':assert all(set(r)=={'token_id','book','block','ciphertext'} for r in raw)
 for x,y in zip(natural,raw):
  for k in ['token_id','book','block']:assert x[k]==y[k]
  assert len(x['ciphertext'])==len(y['ciphertext'])
 assert Counter(''.join(r['ciphertext'] for r in raw))==Counter(''.join(r['ciphertext'] for r in natural));return raw

def verify(view,arm,family):
 out=OUT/f'{view}_{arm}_{family}';assert not (out/'verification.json').exists();reg=load('data/metadata/E098_preregistration.json');freeze=load(OUT/'frozen.json');assert reg['frozen_utc']<freeze['created_utc']<load(out/'started.json')['created_utc']
 for p,h in {**reg['input_hashes'],**freeze['hashes'],reg['protocol']:reg['sha256'],**load(out/'completed.json')['hashes']}.items():assert sha(p)==h
 st=get_state(view);assert st==load('results/E079/v1/models.json')[view];ref=decoder(st);a=next(r['alphabet'] for r in load('results/E076/v1/evaluation_keys.json') if r['view']==view);key=load(OUT/'keys.json')[view][arm];assert sorted(key)==list(range(len(a)));raw=source(view,arm);chunks=[]
 for r in raw:
  group=(r['book'],r['block'],'|'.join(r['token_id'].split('|')[:3]))
  if not chunks or chunks[-1][0]!=group:chunks.append((group,[]))
  chunks[-1][1].append(r)
 lex=defaultdict(list)
 for w in st['words']:lex[tuple(Counter(w)[ch] for ch in a)].append(w)
 req=readgz(OUT/'requests'/f'{view}_{arm}.jsonl.gz');assert len(req)==len(chunks);pu=defaultdict(lambda:Fraction(1));counts=Counter()
 for si,((book,block,verse),rr) in enumerate(chunks):
  cs=[]
  for r in rr:
   cv=Counter(ord(c)-0xE000 for c in r['ciphertext']);vec=[0]*len(a)
   for i,n in cv.items():vec[key[i]]=n
   cs.append(sorted(lex.get(tuple(vec),[])) or ['<UNK>'])
  u=Fraction(1)
  for c in cs:u*=max(Fraction(2*st['words'].get(w,0)+1,2*st['n']+st['k']) for w in c)
  g=book+'|'+str(block);expected=dict(segment=si,group=g,token_ids=[r['token_id'] for r in rr],lengths=[len(r['ciphertext']) for r in rr],candidates=cs,unigram_probability=[u.numerator,u.denominator]);assert req[si]==expected;pu[g]*=u;counts[g]+=len(rr)
 assert sorted(counts.values())==[500]*4;groups=sorted(counts);paths=readgz(out/'paths.jsonl.gz');assert len(paths)==100*len(req);products={g:[] for g in groups};scores=[];actual=[];movement=Counter()
 for rep in range(100):
  rng=random.Random(980000+10000*VIEWS.index(view)+1000*FAMILIES.index(family)+rep);prod={g:Fraction(1) for g in groups}
  for si,r in enumerate(req):
   order=list(range(len(r['token_ids'])))
   if rep:
    if family=='ALL':rng.shuffle(order)
    else:
     bins=defaultdict(list)
     for j,n in enumerate(r['lengths']):bins[n].append(j)
     for n in sorted(bins):
      src=bins[n].copy();rng.shuffle(src)
      for dst,j in zip(bins[n],src):order[dst]=j
    movement['slots']+=len(order);movement['identity_moved']+=sum(i!=j for i,j in enumerate(order));movement['candidate_changed']+=sum(r['candidates'][i]!=r['candidates'][j] for i,j in enumerate(order))
   dec=ref([r['candidates'][j] for j in order]);assert paths[rep*len(req)+si]==dict(repetition=rep,segment=si,order=order,bigram=dec['bigram'],best_probability=dec['best_probability'],optimal_paths=dec['optimal_paths']);prod[r['group']]*=Fraction(*dec['best_probability'])
   if rep==0:
    for tid,c,u,b in zip(r['token_ids'],r['candidates'],dec['unigram'],dec['bigram']):actual.append(dict(token_id=tid,group=r['group'],candidates=c,unigram=u,bigram=b))
  for g in groups:products[g].append(prod[g]);scores.append(dict(repetition=rep,group=g,n=counts[g],context_probability_sha256=rational_hash(prod[g]),unigram_probability_sha256=rational_hash(pu[g]),score=score(prod[g],pu[g],counts[g])))
 assert scores==readgz(out/'group_scores.jsonl.gz') and actual==readgz(out/'actual_predictions.jsonl.gz');ranks=[]
 for g in groups:
  p=products[g];ss=[score(x,pu[g],counts[g]) for x in p];hi=sum(x>p[0] for x in p[1:]);eq=sum(x==p[0] for x in p[1:]);rr=[r for r in actual if r['group']==g];empty=sum(r['candidates']==['<UNK>'] for r in rr);one=sum(len(r['candidates'])==1 and r['candidates']!=['<UNK>'] for r in rr);many=sum(len(r['candidates'])>1 for r in rr)
  ranks.append(dict(view=view,arm=arm,family=family,group=g,n=counts[g],references=99,greater=hi,equal=eq,less=99-hi-eq,rank_numerator=1+hi+eq,rank_denominator=100,all_tied=eq==99,actual_score=ss[0],reference_min=min(ss[1:]),reference_median=statistics.median(ss[1:]),reference_max=max(ss[1:]),actual_minus_reference_mean=ss[0]-statistics.mean(ss[1:]),known=counts[g]-empty,unknown=empty,singleton=one,ambiguous=many));assert empty+one+many==counts[g]
 assert ranks==load(out/'ranks.json');dump(out/'verification.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),exact_paths=len(paths),prediction_positions=200000,group_products=len(scores),ranks=len(ranks),movement=dict(movement)));print(out.name,'verified',flush=True)
def final():
 assert not (OUT/'validation.json').exists();summary=[];checks=[];natural_accuracy=[];keys=load(OUT/'keys.json');selection=load('results/E082/v1/selected_keys.json');assert selection['frozen_utc']<load('results/E082/v1/evaluation_started.json')['created_utc']
 for view in VIEWS:
  assert keys[view]['NATURAL']==next(r['key'] for r in load('results/E076/v1/selected_keys.json')['rows'] if r['arm']=='U' and r['view']==view)
  for ci in [0,1]:
   outputs=[json.loads(gzip.decompress((ROOT/f'results/E082/v1/search_{view}_{ci}_{j}.json.gz').read_bytes())) for j in range(4)];winner=sorted(outputs,key=lambda x:(-x['final_score'],x['start']))[0];assert winner['final_key']==keys[view]['NULL'+str(ci)]
  for family in FAMILIES:
   baseline=None
   for arm in ARMS:
    out=OUT/f'{view}_{arm}_{family}';v=load(out/'verification.json');assert v['status']=='pass' and v['verifier_sha256']==sha(__file__);checks.append(v);summary+=load(out/'ranks.json');perms=[(r['repetition'],r['segment'],r['order']) for r in readgz(out/'paths.jsonl.gz')]
    if baseline is None:baseline=perms
    else:assert baseline==perms
  for arm in ARMS:
   a=load(OUT/f'{view}_{arm}_ALL/ranks.json');b=load(OUT/f'{view}_{arm}_LENGTH/ranks.json')
   for x,y in zip(a,b):
    for k in ['actual_score','known','unknown','singleton','ambiguous']:assert x[k]==y[k]
  # Explicit natural-only accuracy audit; never used as a synthetic target.
  targets={r['token_id']:r['target'] for r in readgz(f'results/E076/v1/evaluation_{view}.jsonl.gz')};pred=readgz(OUT/f'{view}_NATURAL_ALL/actual_predictions.jsonl.gz')
  for g in sorted({r['group'] for r in pred}):
   rr=[r for r in pred if r['group']==g];c=sum(r['bigram']==targets[r['token_id']] for r in rr);u=sum(r['bigram']=='<UNK>' for r in rr);natural_accuracy.append(dict(view=view,arm='NATURAL',group=g,n=len(rr),correct=c,unknown=u,wrong=len(rr)-c-u))
 tests=(OUT/'tests.txt').read_text();assert 'OK' in tests;import re;n=int(re.search(r'Ran (\d+) tests',tests)[1]);dump(OUT/'summary.json',summary);dump(OUT/'natural_accuracy.json',natural_accuracy);prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',created_utc=datetime.now(timezone.utc).isoformat(),verifier_sha256=sha(__file__),configurations=len(checks),exact_paths=sum(v['exact_paths'] for v in checks),prediction_positions=sum(v['prediction_positions'] for v in checks),group_products=sum(v['group_products'] for v in checks),ranks=len(summary),tests=n,prior_unique_hash_checks=len(prior),main_holdout_used=False));print(load(OUT/'validation.json'),flush=True)
if __name__=='__main__':final() if sys.argv[1]=='final' else verify(*sys.argv[1:4])
