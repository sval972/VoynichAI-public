"""Independent mathematical reference for scoped Hauer-Kondrak (2016) functions.
Original authors Bradley Hauer and Grzegorz Kondrak; original code CC BY-SA4.0.
This separately written reference is also offered under CC BY-SA4.0.
"""
import re,math
from collections import Counter
from fractions import Fraction

def distributions(text,remove='',threshold=0):
 counts=Counter();patterns=Counter();lengths=Counter()
 for line in text.splitlines(keepends=True):
  if line.endswith('\n'):line=line[:-1]
  if remove:line=re.sub(remove,'',line.lower())
  counts.update(re.sub(r'\s','',line))
  words=re.split(r'\s+',line)
  while words and words[-1]=='':words.pop()
  for word in words:
   lengths[str(len(word))]+=1
   if len(word)<=50:patterns[','.join(map(str,sorted(Counter(word).values(),reverse=True)))]+=1
 def norm(d):
  d={k:v for k,v in d.items() if v>=threshold};total=sum(d.values());return {k:Fraction(v,total) for k,v in d.items()}
 total=sum(counts.values())
 return dict(unigram=[Fraction(v,total) for v in sorted(counts.values(),reverse=True)],pattern=norm(patterns),length=norm(lengths))
def coefficient(p,q):return sum(math.sqrt(float(p.get(k,0))*float(q.get(k,0))) for k in set(p)|set(q))
def bhattacharyya(p,q):
 bc=coefficient(p,q);return -math.log(bc) if bc else math.inf

def joint_decomposition(p,q):
 assert all(v>=0 for d in [p,q] for v in d.values()) and abs(sum(p.values())-1)<1e-12 and abs(sum(q.values())-1)<1e-12
 def length(k):return sum(map(int,k.split(','))) if k else 0
 strata=sorted({length(k) for k in set(p)|set(q)});terms=[]
 for n in strata:
  a={k:v for k,v in p.items() if length(k)==n};b={k:v for k,v in q.items() if length(k)==n};pa,pb=sum(a.values()),sum(b.values());weight=math.sqrt(pa*pb)
  conditional=coefficient({k:v/pa for k,v in a.items()},{k:v/pb for k,v in b.items()}) if pa and pb else None
  terms.append(dict(length=n,p_mass=pa,q_mass=pb,length_weight=weight,conditional_coefficient=conditional,contribution=weight*conditional if conditional is not None else 0))
 direct=coefficient(p,q);summed=sum(t['contribution'] for t in terms);length_only=sum(t['length_weight'] for t in terms)
 return dict(joint_coefficient=direct,decomposed_coefficient=summed,length_coefficient=length_only,conditional_overlap_loss=length_only-direct,terms=terms,distance=-math.log(direct) if direct else 'inf')
