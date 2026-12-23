"""Exact integer fixed-margin reference; no inferential exchangeability assertion."""
from math import comb
from fractions import Fraction
from collections import Counter
CELLS=('interior_r','interior_m','last_r','last_m')
def rat(x):
 x=Fraction(x);return dict(numerator=str(x.numerator),denominator=str(x.denominator),decimal=float(x))
def distribution(c):
 if set(c)!=set(CELLS) or any(type(v)!=int or v<0 for v in c.values()):raise ValueError('Invalid cells')
 n=sum(c.values());l=c['last_r']+c['last_m'];m=c['interior_m']+c['last_m'];lo=max(0,m-(n-l));hi=min(l,m)
 weights=[comb(l,x)*comb(n-l,m-x) for x in range(lo,hi+1)];den=comb(n,m);assert sum(weights)==den
 return lo,weights,den,Fraction(l*m,n) if n else Fraction(0)
def total(strata):
 lo=0;weights=[1];den=1;expected=Fraction(0);observed=0
 for s in strata:
  sl,sw,sd,se=distribution(s['counts']);out=[0]*(len(weights)+len(sw)-1)
  for i,a in enumerate(weights):
   for j,b in enumerate(sw):out[i+j]+=a*b
  lo+=sl;weights=out;den*=sd;expected+=se;observed+=s['counts']['last_m']
 assert sum(weights)==den;assert sum(Fraction((lo+i)*w,den) for i,w in enumerate(weights))==expected
 tail=Fraction(sum(w for i,w in enumerate(weights) if lo+i>=observed),den)
 return dict(strata=len(strata),occurrences=sum(sum(s['counts'].values()) for s in strata),observed_last_m=observed,expected_last_m=rat(expected),excess=rat(observed-expected),upper_tail=rat(tail),distribution=dict(offset=lo,weights=[str(w) for w in weights],denominator=str(den)))
def analyze(strata,readiness):
 groups=sorted({s['context'][1] for s in strata});variable=[s for s in strata if s['variable']];n=sum(s['occurrences'] for s in variable);fc=Counter();bc=Counter()
 for s in variable:fc[s['context'][1]]+=s['occurrences'];bc[s['context'][0]]+=s['occurrences']
 individual=[]
 for s in strata:individual.append(dict(context=s['context'],counts=s['counts'],variable=s['variable'],reference=total([s])))
 byfolio={g:total([s for s in strata if s['context'][1]==g]) for g in groups};leave={g:total([s for s in strata if s['context'][1]!=g]) for g in groups}
 return dict(reference=total(strata),stratum_references=individual,by_folio=byfolio,leave_one_folio_out=leave,variable_strata=len(variable),variable_occurrences=n,variable_folios=len(fc),variable_bases=len(bc),folio_occurrences=dict(sorted(fc.items())),base_occurrences=dict(sorted(bc.items())),maximum_folio_fraction=max(fc.values(),default=0)/n if n else None,ready_E031=readiness)
