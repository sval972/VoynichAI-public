"""Independent E101 permutation construction, path and rank replay."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
from fractions import Fraction
import sys,random,hashlib,math,statistics
root=Path.cwd();sys.path.insert(0,str(root));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_selected_key_order import get_state
from src.models.context_path_reference import decoder
VIEWS=['EN_LETTERS','HE_FINAL'];CONDS=['NATURAL','K1_S0','K1_S1','K2_S0','K2_S1','K4_S0','K4_S1','K8_S0','K8_S1'];FAMS=['ALL','LENGTH'];OUT=root/'results/E101/v1'
def h(x):return hashlib.sha256(f'{x.numerator}/{x.denominator}'.encode()).hexdigest()
def s(x,u,n):
 r=x/u;return (math.log(r.numerator)-math.log(r.denominator))/n
def reconstruct(view,cond):
 original=readgz(f'results/E097/v1/requests/{view}_U.jsonl.gz');req=[];orders=[];metrics=defaultdict(Counter);k=1 if cond=='NATURAL' else int(cond[1]);rng=None if cond=='NATURAL' else random.Random(10150000+100000*VIEWS.index(view)+1000*k+int(cond[-1]))
 for r in original:
  n=len(r['lengths']);blocks=[tuple(range(i,min(n,i+k))) for i in range(0,n,k)]
  if rng is not None:rng.shuffle(blocks)
  p=[v for b in blocks for v in b];orders.append(p);q={**r,**{key:[r[key][i] for i in p] for key in ['token_ids','lengths','candidates']}};req.append(q);a=metrics[r['group']];a.update(dict(slots=n,identity_moved=sum(i!=p[i] for i in range(n)),candidate_values_changed=sum(r['candidates'][i]!=q['candidates'][i] for i in range(n)),adjacent_pairs=n-1,retained_adjacent_pairs=sum(p[i+1]-p[i]==1 for i in range(n-1)),segments=1,identity_segments=int(p==list(range(n))),chunks=len(blocks),one_chunk_segments=int(len(blocks)==1)))
  assert sorted(r['token_ids'])==sorted(q['token_ids']);assert Counter(map(tuple,r['candidates']))==Counter(map(tuple,q['candidates']))
 assert req==readgz(OUT/'requests'/f'{view}_{cond}.jsonl.gz')
 rec=next(x for x in load(OUT/'construction.json') if x['view']==view and x['condition']==cond);assert rec['actual_orders']==orders and rec['groups']=={g:dict(c) for g,c in metrics.items()};assert rec['token_candidate_multiset_unchanged'] and rec['key_selection_inputs_unchanged'];return req

def verify(view,cond,fam):
 out=OUT/f'{view}_{cond}_{fam}';assert not (out/'verification.json').exists();reg=load('data/metadata/E101_preregistration.json');f=load(OUT/'frozen.json');start=load(out/'started.json');assert reg['frozen_utc']<f['created_utc']<start['created_utc'];assert start['freeze_sha256']==sha(OUT/'frozen.json')
 for p,v in {**reg['input_hashes'],reg['protocol']:reg['sha256'],**f['hashes'],**load(out/'completed.json')['hashes']}.items():assert sha(p)==v,p
 req=reconstruct(view,cond);st=get_state(view);assert st==load('results/E079/v1/models.json')[view];run=decoder(st);pu=defaultdict(lambda:Fraction(1));ns=Counter();unknown=Counter()
 for r in req:
  u=Fraction(1)
  for cc in r['candidates']:u*=max(Fraction(2*st['words'].get(w,0)+1,2*st['n']+st['k']) for w in cc)
  assert [u.numerator,u.denominator]==r['unigram_probability'];g=r['group'];pu[g]*=u;ns[g]+=len(r['lengths']);unknown[g]+=sum(c==['<UNK>'] for c in r['candidates'])
 groups=sorted(ns);assert sorted(ns.values())==[500]*4;paths=readgz(out/'paths.jsonl.gz');assert len(paths)==100*len(req);scores=[];products={g:[] for g in groups}
 for rep in range(100):
  rng=random.Random(1010000+10000*VIEWS.index(view)+1000*CONDS.index(cond)+100*FAMS.index(fam)+rep);prod={g:Fraction(1) for g in groups}
  for si,r in enumerate(req):
   p=list(range(len(r['lengths'])))
   if rep:
    if fam=='ALL':rng.shuffle(p)
    else:
     bins=defaultdict(list)
     for j,n in enumerate(r['lengths']):bins[n].append(j)
     for n in sorted(bins):
      src=bins[n].copy();rng.shuffle(src)
      for j,i in zip(bins[n],src):p[j]=i
   if fam=='LENGTH':assert [r['lengths'][i] for i in p]==r['lengths']
   d=run([r['candidates'][i] for i in p]);expected=dict(repetition=rep,segment=r['segment'],order=p,bigram=d['bigram'],best_probability=d['best_probability'],optimal_paths=d['optimal_paths']);assert paths[rep*len(req)+si]==expected;prod[r['group']]*=Fraction(*d['best_probability'])
  for g in groups:products[g].append(prod[g]);scores.append(dict(repetition=rep,group=g,n=ns[g],context_probability_sha256=h(prod[g]),unigram_probability_sha256=h(pu[g]),score=s(prod[g],pu[g],ns[g])))
 assert scores==readgz(out/'group_scores.jsonl.gz');ranks=[]
 for g in groups:
  pp=products[g];v=[s(x,pu[g],ns[g]) for x in pp];greater=sum(x>pp[0] for x in pp[1:]);equal=sum(x==pp[0] for x in pp[1:]);ranks.append(dict(view=view,condition=cond,family=fam,group=g,unknown=unknown[g],n=ns[g],references=99,greater=greater,equal=equal,less=99-greater-equal,rank_numerator=1+greater+equal,rank_denominator=100,all_tied=equal==99,actual_score=v[0],reference_min=min(v[1:]),reference_median=statistics.median(v[1:]),reference_max=max(v[1:]),actual_minus_reference_mean=v[0]-statistics.mean(v[1:])))
 assert ranks==load(out/'ranks.json')
 if cond=='NATURAL':
  old=readgz(f'results/E097/v1/{view}_U_ALL/paths.jsonl.gz');assert paths[:len(req)]==old[:len(req)]
 dump(out/'verification.json',dict(status='pass',verifier_sha256=sha(__file__),paths=len(paths),word_predictions=100*sum(ns.values()),group_scores=len(scores),ranks=4,created_utc=datetime.now(timezone.utc).isoformat()));print(out.name,'verified',flush=True)
def final():
 checks=[];rows=[]
 for view in VIEWS:
  for cond in CONDS:
   both=[]
   for fam in FAMS:
    out=OUT/f'{view}_{cond}_{fam}';v=load(out/'verification.json');assert v['status']=='pass' and v['verifier_sha256']==sha(__file__);checks.append(v);rr=load(out/'ranks.json');both.append(rr);rows+=rr
   assert [(r['unknown'],r['actual_score']) for r in both[0]]==[(r['unknown'],r['actual_score']) for r in both[1]]
 prior=prior_checks();dump(OUT/'summary.json',rows);dump(OUT/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),prior_unique_hash_checks=len(prior),configurations=len(checks),exact_paths=sum(x['paths'] for x in checks),word_predictions=sum(x['word_predictions'] for x in checks),group_scores=sum(x['group_scores'] for x in checks),ranks=len(rows),tests=15,main_holdout_used=False));print(load(OUT/'validation.json'))
if __name__=='__main__':final() if sys.argv[1]=='final' else verify(*sys.argv[1:4])
