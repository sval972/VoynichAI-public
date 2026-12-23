"""Exact hypergeometric weights for mean fixed-slot cache loss; no tails."""
import math
from fractions import Fraction
from collections import Counter,defaultdict
from src.statistics.page_allocation_controls import checked_slots,SCOPES

def hypergeometric_weights(N,K,n):
 if any(type(x) is not int for x in (N,K,n)) or not 0<=K<=N<=100000 or not 0<=n<=N:raise ValueError('Bounded integer population, success and sample counts required')
 denominator=math.comb(N,n);out=[(m,Fraction(math.comb(K,m)*math.comb(N-K,n-m),denominator)) for m in range(max(0,n-(N-K)),min(K,n)+1)]
 if sum((p for m,p in out),Fraction(0))!=1:raise ArithmeticError('Hypergeometric mass must sum exactly to one')
 return out

def expected_allocation_score(slots,scope):
 rows=checked_slots(slots)
 if scope not in SCOPES:raise ValueError('Named fixed allocation scope required')
 pages={};sizes=Counter();strata=defaultdict(list);base={};chars=Counter()
 for z in rows:
  p=z['page'];pages[p]=(z['folio_group'],z['fold']);L=len(z['token']);sizes[p,L]+=1;strata[z['folio_group'] if scope=='physical_group' else z['fold'],L].append(z);base[z['fold'],z['token']]=z['base_nll_bits'];chars[p]+=L
 parts=defaultdict(list);marginals=[]
 for (p,L),n in sizes.items():parts[p].append(math.fsum(math.log2(20+j) for j in range(n)))
 for key,items in strata.items():
  N=len(items);counts=Counter(z['token'] for z in items);pagecounts=Counter(z['page'] for z in items)
  for word,K in counts.items():
   b=base[items[0]['fold'],word];terms=[b-math.log2(20)]+[-math.log2(j)-math.log1p(20/j*2**-b)/math.log(2) for j in range(1,K)];factors=[0.]+[math.fsum(terms[:m]) for m in range(1,K+1)]
   for p,n in pagecounts.items():
    weights=hypergeometric_weights(N,K,n);value=math.fsum(float(prob)*factors[m] for m,prob in weights);parts[p].append(value);marginals.append(dict(page=p,word=word,stratum=list(key),N=N,K=K,n=n,expected_count_factor_nll_bits=value,hypergeometric_mean_count=float(sum((m*prob for m,prob in weights),Fraction(0)))))
 pagebits={p:math.fsum(parts[p]) for p in pages};groups=defaultdict(list);groupchars=Counter()
 for p,b in pagebits.items():g=pages[p][0];groups[g].append(b);groupchars[g]+=chars[p]
 leafbits={g:math.fsum(values)/groupchars[g] for g,values in groups.items()};return dict(page_nll_bits=pagebits,folio_bits_per_character=leafbits,folio_weighted_bits=math.fsum(leafbits.values())/len(leafbits),character_weighted_bits=math.fsum(pagebits.values())/sum(chars.values()),total_nll_bits=math.fsum(pagebits.values()),marginal_terms=marginals,scope=scope,mean_only_not_variance_or_tail=True)
