"""E057 complementary anonymous frequencies; fixed exact feature weighting."""
from collections import Counter
from fractions import Fraction
from src.statistics.multiplicity_benchmark import fingerprint,supported,distance
FAMILIES=['PARTITION','FREQUENCY','COMBINED']
def feature(words):
 counts=sorted(Counter(''.join(words)).values(),reverse=True)
 return dict(partition=fingerprint(words),rank_counts=counts,characters=sum(counts),nonempty_letter_words=all(w and all(c.isalpha() for c in w) for w in words))
def frequency_distance(a,b):
 if not a['characters'] or not b['characters']:raise ValueError('Empty character support')
 ca,cb=a['rank_counts'],b['rank_counts'];n=max(len(ca),len(cb));return sum((abs(Fraction(ca[i] if i<len(ca) else 0,a['characters'])-Fraction(cb[i] if i<len(cb) else 0,b['characters'])) for i in range(n)),Fraction(0))/2
def support(f,role,family):
 freq=f['partition']['tokens']==(500 if role=='query' else 10000) and f['characters']>0 and f['nonempty_letter_words']
 part=supported(f['partition'],5 if role=='query' else 50)
 return part if family=='PARTITION' else freq if family=='FREQUENCY' else part and freq

def infer(query,candidates,family):
 if family not in FAMILIES:raise ValueError(family)
 if not support(query,'query',family) or not all(support(f,'candidate',family) for f in candidates.values()):return dict(scorable=False,distances={},nearest=[],prediction=None,minimum=None)
 ds={}
 for label,f in candidates.items():
  if family=='PARTITION':d=distance(query['partition'],f['partition'])
  elif family=='FREQUENCY':d=frequency_distance(query,f)
  else:d=(distance(query['partition'],f['partition'])+frequency_distance(query,f))/2
  ds[label]=d
 low=min(ds.values());nearest=sorted(k for k,v in ds.items() if v==low)
 return dict(scorable=True,distances={k:str(v) for k,v in sorted(ds.items())},nearest=nearest,prediction=nearest[0] if len(nearest)==1 else None,minimum=str(low))
