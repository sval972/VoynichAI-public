"""Exact entropy signatures from rational weights: coefficients of log2(primes)."""
from fractions import Fraction as F
from collections import defaultdict
from itertools import permutations

def factors(n):
 if type(n)is not int or n<1:raise ValueError('positive integer')
 out={};d=2
 while d*d<=n:
  while n%d==0:out[d]=out.get(d,0)+1;n//=d
  d+=1
 if n>1:out[n]=out.get(n,0)+1
 return out

def combine(*terms):
 out=defaultdict(F)
 for coefficient,signature in terms:
  for prime,v in signature.items():out[prime]+=coefficient*v
 return {p:v for p,v in sorted(out.items(),key=lambda z:int(z[0])) if v}

def entropy(weights):
 if not isinstance(weights,dict) or not weights:raise ValueError('nonempty exact weight mapping')
 if any(isinstance(v,bool) or not isinstance(v,(int,F)) or v<0 for v in weights.values()):raise ValueError('nonnegative exact weights')
 total=sum(weights.values(),F(0))
 if not total:raise ValueError('positive total')
 terms=[]
 for v in weights.values():
  if not v:continue
  p=F(v)/total
  for prime,e in factors(p.numerator).items():terms.append((-p*e,{str(prime):F(1)}))
  for prime,e in factors(p.denominator).items():terms.append((p*e,{str(prime):F(1)}))
 return combine(*terms)

def conditional(events):
 groups=defaultdict(lambda:defaultdict(F))
 for context,target,weight in events:
  if isinstance(weight,bool) or not isinstance(weight,(int,F)) or weight<0:raise ValueError('exact nonnegative event weights')
  if weight:groups[context][target]+=weight
 total=sum((sum(v.values(),F(0)) for v in groups.values()),F(0))
 if not total:raise ValueError('nonempty scoring cohort')
 return combine(*[(sum(v.values(),F(0))/total,entropy(dict(v))) for v in groups.values()])

def code_words(p,shuffled=False):
 if isinstance(p,bool) or not isinstance(p,(int,F)) or not 0<=p<=1 or type(shuffled)is not bool:raise ValueError('exact p/boolmode')
 words=defaultdict(F)
 for word,mass in [('qroa',F(p)),('qrob',1-F(p))]:
  if not mass:continue
  variants=[''.join(s) for s in permutations(word)] if shuffled else [word]
  for text in variants:words[text]+=mass/len(variants)
 return dict(words)

def measure(words):
 if not isinstance(words,dict) or any(not isinstance(w,str) or len(w)!=4 for w in words):raise ValueError('four-glyph words')
 entropy(words);position=[defaultdict(F) for _ in range(4)];marginal=defaultdict(F);two=[];three=[];rawtwo=[];rawthree=[]
 for word,mass in words.items():
  for i,c in enumerate(word):position[i][c]+=mass;marginal[c]+=mass
  for i in range(1,4):rawtwo.append((word[i-1],word[i],mass))
  for i in (2,3):
   two.append((word[i-1],word[i],mass));three.append((word[i-2:i],word[i],mass));rawthree.append((word[i-2:i],word[i],mass))
 h2,h3=conditional(two),conditional(three);return dict(positional=[entropy(dict(x)) for x in position],marginal=entropy(dict(marginal)),common_target_positions=[3,4],common_bigram=h2,common_trigram=h3,common_gain=combine((1,h2),(-1,h3)),raw_bigram_positions=[2,3,4],raw_trigram_positions=[3,4],raw_bigram=conditional(rawtwo),raw_trigram=conditional(rawthree),raw_difference=combine((1,conditional(rawtwo)),(-1,conditional(rawthree))))

def cyclic_original(words):
 two=[];three=[]
 for previous,pm in words.items():
  for current,cm in words.items():
   s=previous+current
   for i in range(4,8):two.append((s[i-1],s[i],pm*cm));three.append((s[i-2:i],s[i],pm*cm))
 h2,h3=conditional(two),conditional(three);return dict(bigram=h2,trigram=h3,gain=combine((1,h2),(-1,h3)))