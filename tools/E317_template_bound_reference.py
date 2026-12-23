"""Independent action-chain enumeration and constrained-source upper sums."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from tools.E314_writing_bound_certificate_audit import writing_bound as first_writing_bound

def enumerate_templates(A,c,observed):
 @lru_cache(None)
 def chains(j):
  if j==len(observed):return ((),)
  choices=[]
  if observed[j] in A:choices.append((('L',observed[j],1),1))
  for i,u in enumerate(c['units']):
   if observed.startswith(u,j):choices.extend((('B',i,k),len(u)) for k in range(1,c['bound']+1))
  for i,(s,u) in enumerate(c['rules']):
   if observed.startswith(u,j):choices.append((('R',i,len(s)),len(u)))
  return tuple((label,)+rest for label,length in choices for rest in chains(j+length))
 templates=[]
 for labels in chains(0):
  slots=[];starts=[];weight=F(1)
  for kind,index,k in labels:
   starts.append(len(slots))
   if kind=='L':slots.append(index)
   elif kind=='B':slots.extend([None]*k);weight*=c['background']
   else:slots.extend(c['rules'][index][0]);weight*=c['weights'][index]
  templates.append(dict(pattern=tuple(slots),starts=tuple(starts),labels=labels,numerator=weight))
 return templates

class ConstrainedReference:
 def __init__(self,ref):self.source=ref
 @lru_cache(None)
 def maximum(self,g,pattern):
  ref=self.source;ctx=ref.reps[g]
  if not pattern:return ref.rows[ctx][-1]
  allowed=ref.A if pattern[0] is None else (pattern[0],)
  return max(ref.rows[ctx][ref.columns[c]]*self.maximum(ref.groups[ctx[1],c],pattern[1:]) for c in allowed)
 @lru_cache(None)
 def exhaustive(self,ctx,pattern):
  ref=self.source;values=[]
  for seq in product(*(ref.A if c is None else (c,) for c in pattern)):
   mass=F(1);at=ctx
   for char in (*seq,None):mass*=ref.rows[at][ref.columns[char]];at=at[1],char
   values.append(mass)
  return max(values)

def merge_prefix(template,prefix):
 slots=list(template['pattern'])
 if len(prefix)>len(slots):return None
 for i,c in enumerate(prefix):
  if slots[i] is not None and slots[i]!=c:return None
  slots[i]=c
 return tuple(slots)

def denominator_lower(c,slots,starts):
 den=F(1);masks=[];n=len(slots)
 for i in starts:
  confirmed=[]
  for ri,(spelling,unit) in enumerate(c['rules']):
   if i+len(spelling)<=n and all(slots[i+k]==char for k,char in enumerate(spelling)):confirmed.append(ri)
  masks.append(tuple(confirmed));den*=F(1)+len(c['units'])*min(c['bound'],n-i)*c['background']+sum((c['weights'][ri] for ri in confirmed),F())
 return den,tuple(masks)

def template_sum(ref,c,obs,pre,p,ctx,N,templates=None):
 if not hasattr(ref,'E317_constraints'):ref.E317_constraints=ConstrainedReference(ref)
 patterns=enumerate_templates(ref.A,c,obs) if templates is None else templates;total=F()
 for template in patterns:
  merged=merge_prefix(template,pre)
  if merged is None or len(merged)>N:continue
  den,masks=denominator_lower(c,merged,template['starts']);maximum=ref.E317_constraints.maximum(ref.groups[ctx],merged[len(pre):]);total+=p*maximum*template['numerator']/den
 return total

def writing_bound(ref,c,obs,pre,p,ctx,N):return min(first_writing_bound(ref,c,obs,pre,p,ctx,N),template_sum(ref,c,obs,pre,p,ctx,N))

def template_key(t):return tuple(t['pattern']),tuple(t['starts']),tuple(tuple(v) for v in t['labels']),t['numerator'] if isinstance(t['numerator'],F) else F(*t['numerator'])

def word_template_mass(word,templates,c):
 total=F();paths=0
 for t in templates:
  slots=t['pattern']
  if len(slots)!=len(word) or any(s is not None and s!=w for s,w in zip(slots,word)):continue
  den,masks=denominator_lower(c,tuple(word),t['starts']);total+=t['numerator']/den;paths+=1
 return total,paths
