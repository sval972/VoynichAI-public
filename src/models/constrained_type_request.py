"""E076 requests: no truth key or evaluation text is accepted."""
import copy,random
from collections import Counter

def make_request(original,initial_keys=None,cipher_set=None,branch=None):
 r=copy.deepcopy(original);a=r['alphabet'];k=len(a)
 for b in r['cipher_bags']:b['weight']=1
 if cipher_set is None:
  assert initial_keys is not None and branch is None;r['partition']=None;r['initial_keys']=copy.deepcopy(initial_keys);return r
 assert branch in range(4);plain=[i for i,c in enumerate(a) if c in set('ךםןףץ')];assert len(plain)==len(cipher_set)==5;cg=sorted(cipher_set);pc=Counter();cc=Counter();index={c:i for i,c in enumerate(a)}
 for row in original['fit_words']:
  for c in row['word']:pc[index[c]]+=row['count']
 for row in original['cipher_bags']:
  for i,n in row['counts']:cc[i]+=n*row['weight']
 groups=[(cg,plain),([i for i in range(k) if i not in cg],[i for i in range(k) if i not in plain])];keys=[]
 for start in range(4):
  key=[None]*k;rng=random.Random(76000+10*branch+start)
  for cipher,plain_group in groups:
   if start:
    dest=list(plain_group);rng.shuffle(dest);pairs=zip(cipher,dest)
   else:pairs=zip(sorted(cipher,key=lambda i:(-cc[i],i)),sorted(plain_group,key=lambda i:(-pc[i],i)))
   for i,j in pairs:key[i]=j
  keys.append(key)
 r['partition']=dict(cipher=cg,plain=plain);r['initial_keys']=keys;return r
