"""Preserve whole candidate sets while reordering contiguous local fragments."""
import random
from collections import Counter
from src.statistics.length_order import conditioned_order
VIEWS=['EN_LETTERS','HE_FINAL'];CONDITIONS=['NATURAL']+[f'K{k}_S{s}' for k in [1,2,4,8] for s in [0,1]];FAMILIES=['ALL','LENGTH']
def chunk_order(n,k,rng):
 if type(n)!=int or n<0 or type(k)!=int or k<1:raise ValueError('Invalid length or chunk size')
 chunks=[list(range(i,min(n,i+k))) for i in range(0,n,k)];rng.shuffle(chunks);return [i for c in chunks for i in c]
def actual_orders(req,view,condition):
 if view not in VIEWS or condition not in CONDITIONS:raise ValueError('Unknown condition')
 if condition=='NATURAL':return [list(range(len(r['lengths']))) for r in req]
 k,s=map(int,condition.replace('K','').replace('S','').split('_'));rng=random.Random(10150000+100000*VIEWS.index(view)+1000*k+s)
 return [chunk_order(len(r['lengths']),k,rng) for r in req]
def reorder(r,p):
 n=len(r['token_ids'])
 if sorted(p)!=list(range(n)):raise ValueError('Not a permutation')
 return {**r,**{k:[r[k][i] for i in p] for k in ['token_ids','lengths','candidates']}}
def metrics(r,p,k):
 n=len(p);return dict(slots=n,identity_moved=sum(i!=j for i,j in enumerate(p)),candidate_values_changed=sum(r['candidates'][i]!=r['candidates'][j] for i,j in enumerate(p)),adjacent_pairs=max(0,n-1),retained_adjacent_pairs=sum(b==a+1 for a,b in zip(p,p[1:])),segments=1,identity_segments=int(p==list(range(n))),chunks=(n+k-1)//k,one_chunk_segments=int(n<=k))
def reference_orders(req,view,condition,family,rep):
 if rep not in range(100) or family not in FAMILIES:raise ValueError('Invalid reference')
 rng=random.Random(1010000+10000*VIEWS.index(view)+1000*CONDITIONS.index(condition)+100*FAMILIES.index(family)+rep);out=[]
 for r in req:
  p=list(range(len(r['lengths'])))
  if rep:
   if family=='ALL':rng.shuffle(p)
   else:p=conditioned_order(r['lengths'],rng)
  out.append(p)
 return out
