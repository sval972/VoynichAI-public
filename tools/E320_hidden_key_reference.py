from fractions import Fraction as F
from itertools import product
from math import lcm
import random
from tools.E295_control_spec import SOURCES,ALPHA
from tools.E295_forward_reference import source_tables,source_probability
from tools.E319_raw_mapped_forward_reference import matched_mapped_paths

OBS=tuple(''.join(c) for n in range(4) for c in product('xy',repeat=n))
KEYS=({'a':'x','b':'y'},{'a':'y','b':'x'})
PROFILES=tuple(SOURCES)+tuple({w.translate(str.maketrans('ab','ba')):n for w,n in wc.items()} for wc in SOURCES)
def reference_table():
 records=[]
 for si,wc in enumerate(PROFILES):
  A,table=source_tables(wc,ALPHA)
  for mi,key in enumerate(KEYS):
   bins=[]
   for obs in OBS:
    Z=F()
    for n in range(2*len(obs)+1):
     for chars in product(A,repeat=n):
      word=''.join(chars);Z+=source_probability(word,table)*matched_mapped_paths(word,obs,('x','y'),2,(),F(1,5),(),key)['mass']
    bins.append(Z)
   total=sum(bins,F());records.append(dict(profile=si,key=mi,word_counts=wc,literal_map=key,bins=bins,normalizer=total,conditional=[z/total for z in bins],observable_class=(si%2,1-mi if si>=2 else mi)))
 return records
def draws(probabilities,seed):
 D=lcm(*(p.denominator for p in probabilities));weights=[p.numerator*(D//p.denominator) for p in probabilities];assert sum(weights)==D;rng=random.Random(seed);sample=[]
 for i in range(128):
  k=rng.randrange(D)
  for j,w in enumerate(weights):
   if k<w:sample.append(OBS[j]);break
   k-=w
 return sample
