"""Separate recursive Euler replay and full-path rational audit, E102."""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from datetime import datetime,timezone
import sys,random,hashlib,math
root=Path.cwd();sys.path.insert(0,str(root));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz,prior_checks
from tools.verify_selected_key_order import get_state
from src.models.context_path_reference import decoder
OUT=root/'results/E102/v1';VIEWS=['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']
def digest(x):return hashlib.sha256(f'{x.numerator}/{x.denominator}'.encode()).hexdigest()
def score(x,u,n):
 q=x/u;return (math.log(q.numerator)-math.log(q.denominator))/n
reg=load('data/metadata/E102_preregistration.json');freeze=load(OUT/'frozen.json')
for p,h in {**reg['input_hashes'],reg['protocol']:reg['sha256'],**freeze['hashes']}.items():assert sha(p)==h
allgroups=[];total=0
for view in VIEWS:
 st=get_state(view);assert st==load('results/E079/v1/models.json')[view];decode=decoder(st);trans={(a,b):n for a,b,n in st['transitions']}
 def probability(words):
  p=Fraction(1);a='<BOS>'
  for b in words:
   p*=(Fraction(trans.get((a,b),0))+20*Fraction(2*st['words'].get(b,0)+1,2*st['n']+st['k']))/(st['contexts'].get(a,0)+20);a=b
  return p
 def edge_counts(words):return Counter(zip(['<BOS>']+words[:-1],words))
 req=readgz(f'results/E097/v1/requests/{view}_U.jsonl.gz');old=readgz(f'results/E097/v1/{view}_U_ALL/paths.jsonl.gz')[:len(req)]
 for seed in [0,1]:
  out=OUT/f'{view}_S{seed}';start=load(out/'started.json');assert reg['frozen_utc']<freeze['created_utc']<start['created_utc'];assert start['freeze_sha256']==sha(OUT/'frozen.json')
  for p,h in load(out/'completed.json')['hashes'].items():assert sha(p)==h
  rows=readgz(out/'certificates.jsonl.gz');assert len(rows)==len(req);rng=random.Random(1020000+1000*VIEWS.index(view)+seed);tot=defaultdict(Counter);prod=defaultdict(lambda:[Fraction(1),Fraction(1),Fraction(1)])
  for r,o,saved in zip(req,old,rows):
   orig=decode(r['candidates']);assert orig['bigram']==o['bigram'] and orig['best_probability']==o['best_probability'];w=orig['bigram'];n=len(w);e=list(zip(['<BOS>']+w[:-1],w));adj=defaultdict(list)
   for i,(a,b) in enumerate(e):adj[a].append(i)
   for a in sorted(adj):rng.shuffle(adj[a])
   reverse=[]
   def visit(a):
    while adj[a]:
     i=adj[a].pop();visit(e[i][1]);reverse.append(i)
   visit('<BOS>');p=list(reversed(reverse));assert p==saved['order'] and sorted(p)==list(range(n));words=[w[i] for i in p];cs=[r['candidates'][i] for i in p]
   assert saved['token_ids']==[r['token_ids'][i] for i in p];assert saved['lengths']==[r['lengths'][i] for i in p];assert saved['candidates']==cs and saved['witness']==words
   assert words[-1]==w[-1] and edge_counts(words)==edge_counts(w);assert saved['transitions']==[[a,b,c] for (a,b),c in sorted(edge_counts(w).items())];assert all(x in c for x,c in zip(words,cs));a=probability(w);b=probability(words);new=decode(cs);c=Fraction(*new['best_probability']);assert a==b==Fraction(*saved['original_probability'])==Fraction(*saved['witness_probability']);assert c>=a and new==saved['new_optimum']
   mm=dict(slots=n,identity_moved=sum(i!=j for i,j in enumerate(p)),candidate_values_changed=sum(r['candidates'][i]!=cs[i] for i in range(n)),witness_values_changed=sum(w[i]!=words[i] for i in range(n)),segments=1,identity_segments=int(p==list(range(n))),candidate_changed_segments=int(cs!=r['candidates']),witness_changed_segments=int(words!=w),adjacent_pairs=n-1,retained_adjacent_pairs=sum(p[i+1]==p[i]+1 for i in range(n-1)),equal_maxima=int(c==a),greater_maxima=int(c>a));assert mm==saved['metrics'];g=r['group'];tot[g].update(mm);prod[g][0]*=a;prod[g][1]*=c;prod[g][2]*=Fraction(*r['unigram_probability']);total+=1
  groups=[]
  for g in sorted(tot):
   a,b,u=prod[g];n=tot[g]['slots'];q=b/a;groups.append(dict(view=view,seed=seed,group=g,**dict(tot[g]),old_probability_sha256=digest(a),new_probability_sha256=digest(b),unigram_probability_sha256=digest(u),old_score=score(a,u,n),new_score=score(b,u,n),maximum_ratio=[q.numerator,q.denominator]))
  assert groups==load(out/'groups.json');allgroups+=groups
  dump(out/'verification.json',dict(status='pass',verifier_sha256=sha(__file__),segments=len(rows),paths_checked=2*len(rows)));print(view,seed,'verified',flush=True)
dump(OUT/'summary.json',allgroups);aggregate=[]
for view in VIEWS:
 for seed in [0,1]:
  rr=[r for r in allgroups if r['view']==view and r['seed']==seed];keys=['slots','identity_moved','candidate_values_changed','witness_values_changed','segments','identity_segments','candidate_changed_segments','witness_changed_segments','equal_maxima','greater_maxima'];aggregate.append(dict(view=view,seed=seed,**{k:sum(r[k] for r in rr) for k in keys}))
dump(OUT/'aggregate.json',aggregate);prior=prior_checks();dump(OUT/'validation.json',dict(status='pass',verifier_sha256=sha(__file__),prior_unique_hash_checks=len(prior),conditions=8,segments=total,paths_checked=total*2,word_predictions=32000,groups=len(allgroups),tests=15,main_holdout_used=False));print(load(OUT/'validation.json'))
