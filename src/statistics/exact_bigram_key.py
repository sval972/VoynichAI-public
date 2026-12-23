"""Exact bijective ordered-bigram objective; local search is not a decipherment."""
from fractions import Fraction as F
from itertools import combinations

def count_streams(streams,K):
 if type(K)is not int or K<1 or not isinstance(streams,(list,tuple)):raise ValueError('literal positive alphabet/list streams')
 start=[0]*K;pairs=[[0]*K for _ in range(K)]
 for stream in streams:
  if not isinstance(stream,(list,tuple)) or any(type(i)is not int or not 0<=i<K for i in stream):raise ValueError('literal in-alphabet symbols')
  if stream:start[stream[0]]+=1
  for a,b in zip(stream,stream[1:]):pairs[a][b]+=1
 return dict(starts=start,pairs=pairs)

class ExactBigramKey:
 def __init__(self,counts,start,transition):
  K=len(start)
  if not K or len(counts['starts'])!=K or len(counts['pairs'])!=K or any(len(r)!=K for r in counts['pairs']) or len(transition)!=K or any(len(r)!=K for r in transition):raise ValueError('complete square arrays')
  if any(type(x)is not int or x<0 for x in counts['starts']+[x for r in counts['pairs'] for x in r]):raise ValueError('nonnegative integer counts')
  weights=list(start)+[x for r in transition for x in r]
  if any(isinstance(x,bool) or not isinstance(x,(int,F)) or x<=0 for x in weights):raise ValueError('positive exact weights')
  self.K=K;self.starts=tuple(counts['starts']);self.pairs=tuple(tuple(r) for r in counts['pairs']);self.start=tuple(map(F,start));self.transition=tuple(tuple(map(F,r)) for r in transition)
 def key(self,key):
  if not isinstance(key,(list,tuple)) or len(key)!=self.K or any(type(x)is not int for x in key) or set(key)!=set(range(self.K)):raise ValueError('complete bijection')
  return tuple(key)
 def score(self,key):
  key=self.key(key);score=F(1)
  for i in range(self.K):
   score*=self.start[key[i]]**self.starts[i]
   for j in range(self.K):score*=self.transition[key[i]][key[j]]**self.pairs[i][j]
  return score
 def swap_ratio(self,key,a,b):
  key=self.key(key)
  if type(a)is not int or type(b)is not int or not(0<=a<self.K and 0<=b<self.K) or a==b:raise ValueError('distinct literal symbol IDs')
  new=list(key);new[a],new[b]=new[b],new[a];ratio=F(1)
  for i in (a,b):ratio*=(self.start[new[i]]/self.start[key[i]])**self.starts[i]
  for i in range(self.K):
   for j in range(self.K):
    if i in (a,b) or j in (a,b):ratio*=(self.transition[new[i]][new[j]]/self.transition[key[i]][key[j]])**self.pairs[i][j]
  return ratio
 def best_swap(self,key):
  key=self.key(key);best=F(1);selected=None
  for a,b in combinations(range(self.K),2):
   ratio=self.swap_ratio(key,a,b)
   if ratio>best:best=ratio;selected=(a,b)
  return selected,best
 def search(self,key,cap=100):
  key=self.key(key)
  if type(cap)is not int or cap<0:raise ValueError('nonnegative integer cap')
  trajectory=[dict(key=list(key),ratio=F(1),pair=None)]
  for step in range(cap):
   pair,ratio=self.best_swap(key)
   if pair is None:return dict(key=list(key),converged=True,trajectory=trajectory,score=self.score(key))
   new=list(key);a,b=pair;new[a],new[b]=new[b],new[a];key=tuple(new);trajectory.append(dict(key=list(key),ratio=ratio,pair=list(pair)))
  pair,ratio=self.best_swap(key)
  return dict(key=list(key),converged=pair is None,trajectory=trajectory,score=self.score(key),cap_reached=pair is not None)