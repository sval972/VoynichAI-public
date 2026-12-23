"""Fixed E188 counts, conditional tails and Holm family; no tuning."""
from collections import Counter
from fractions import Fraction
import hashlib,random
from src.statistics.literal_pair_allocation import lines_of,exact_deviation_extreme
PERMUTATIONS=999

def prepared_counter(rows):
 lines=lines_of(rows);original=[r['token'] for r in rows];den_adj=sum(max(0,len(s)-1) for s in lines);den_all=sum(len(s)*(len(s)-1)//2 for s in lines)
 def score(indices=None):
  words=original if indices is None else [original[i] for i in indices];all_count=0;adj=0
  for positions in lines:
   values=[words[i] for i in positions];c=Counter(values);all_count+=sum(n*(n-1)//2 for n in c.values());adj+=sum(a==b for a,b in zip(values,values[1:]))
  return dict(all_pairs=all_count,adjacent=adj,adjacent_slots=den_adj,all_pair_slots=den_all)
 return score

def rng_for(canonical,scope):return random.Random(int.from_bytes(hashlib.sha256(f'E188-fixed-pairs-v1|{canonical}|{scope}'.encode()).digest()[:16],'big'))

def contrast(observed,values,mean):
 if len(values)!=PERMUTATIONS:raise ValueError('Exactly999draws required')
 tail=sum(exact_deviation_extreme(v,observed,mean) for v in values);return dict(observed=observed,exact_mean=mean,observed_minus_exact_mean=float(Fraction(observed)-Fraction(mean['numerator'],mean['denominator'])),permutations=999,extreme_draws=tail,two_sided_conditional_tail=(1+tail)/1000,minimum_null=min(values),maximum_null=max(values),MonteCarlo_mean=sum(values)/999)

def holm(pvalues):
 if len(pvalues)!=12 or any(not 0<=p<=1 for p in pvalues.values()):raise ValueError('Fixed twelve finite family pvalues required')
 out={};running=0.
 for i,(key,p) in enumerate(sorted(pvalues.items(),key=lambda kv:(kv[1],kv[0]))):running=max(running,(12-i)*p);out[key]=min(1.,running)
 return out
