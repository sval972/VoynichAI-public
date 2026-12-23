"""Independent complete-prefix-cover and exact source-bound audit.

No producer source/maximum/search helper imported. Positive source factors and
path enumeration are reconstructed from the pinned source counts.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from tools.E295_forward_reference import matched_paths

class SourceReference:
 def __init__(self,wc):
  self.A=tuple(sorted(set(''.join(wc))));tokens=(*self.A,None);self.columns={c:i for i,c in enumerate(tokens)};counts=defaultdict(Counter)
  for word,n in wc.items():
   seq=(None,None,*word,None)
   for i in range(2,len(seq)):counts[seq[i-2:i]][seq[i]]+=n
  self.contexts=[(None,None)]+[(None,c) for c in self.A]+list(product(self.A,repeat=2));self.rows={};pool={};signatures={};self.groups={};self.reps=[]
  for ctx in self.contexts:
   cs=counts.get(ctx,{});key=tuple(cs.get(c,0) for c in tokens),sum(cs.values())
   if key not in pool:pool[key]=tuple(F(10*n+1,10*key[1]+len(tokens)) for n in key[0])
   row=pool[key];self.rows[ctx]=row;sig=row,ctx[1]
   if sig not in signatures:signatures[sig]=len(self.reps);self.reps.append(ctx)
   self.groups[ctx]=signatures[sig]
 @lru_cache(None)
 def kernel(self,g,t):
  ctx=self.reps[g];row=self.rows[ctx]
  if not t:return row[-1],''
  options=[]
  for i,c in enumerate(self.A):
   p,tail=self.kernel(self.groups[ctx[1],c],t-1);options.append((row[i]*p,c+tail))
  return min(options,key=lambda pair:(-pair[0],pair[1]))
 @lru_cache(None)
 def bounded(self,g,t):
  current=self.kernel(g,t)[0];return current if not t else max(current,self.bounded(g,t-1))
 def prefix(self,word):
  mass=F(1);ctx=(None,None)
  for char in word:mass*=self.rows[ctx][self.columns[char]];ctx=ctx[1],char
  return mass,ctx
 def prior(self,word):
  mass,ctx=self.prefix(word);return mass*self.rows[ctx][-1]

def audit_search(wc,c,obs,a,reference=None,exhaustive=True):
 ref=reference or SourceReference(wc);A=ref.A;B=c['bound'];N=B*len(obs);assert a['maximum_original_length']==N and a['no_evidence_posterior_or_confidence_claim'] and a['strict_source_bound_pruning_only'] and 'posterior' not in a
 def fraction(p):return p if isinstance(p,F) else F(*p)
 scores={};pathchecks=0
 for r in a['evaluations']:
  word=r['word'];assert word not in scores and len(word)<=N and all(c in A for c in word);pi=ref.prior(word);forward=matched_paths(word,obs,c['units'],B,c['rules'],c['background'],c['weights']);q=forward['mass'];pathchecks+=forward['paths'];assert 0<=q<=1 and (fraction(r['source_prior']),fraction(r['channel_probability']),fraction(r['joint_mass']))==(pi,q,pi*q);scores[word]=pi*q
 positive=[(p,w) for w,p in scores.items() if p];best=min(positive,key=lambda pair:(-pair[0],pair[1])) if positive else (F(),None);lower=fraction(a['exact_optimality_lower_bound']);assert lower==best[0]
 inc=a['incumbent'];assert (inc['word'],fraction(inc['joint_mass']))==(best[1],best[0]) if inc else best==(F(),None)
 cert=a['search_certificate'];expanded={r['prefix']:r for r in cert['expanded']};cut={r['prefix']:r for r in cert['cut']};frontier={r['prefix']:r for r in cert['frontier']};assert all(len(d)==len(cert[k]) for d,k in ((expanded,'expanded'),(cut,'cut'),(frontier,'frontier')));nodes={**expanded,**cut,**frontier};assert len(nodes)==len(expanded)+len(cut)+len(frontier) and a['expansions']==len(expanded)
 boundchecks=0
 for pre,r in nodes.items():
  assert len(pre)<=N and all(c in A for c in pre);p,ctx=ref.prefix(pre);bound=p*ref.bounded(ref.groups[ctx],N-len(pre));assert fraction(r['source_prefix_mass'])==p and fraction(r['source_word_upper_bound'])==bound;boundchecks+=1
  if pre:assert pre[:-1] in expanded
  if pre in expanded:
   assert pre in scores
   if len(pre)<N:assert all(pre+c in nodes for c in A)
  if pre in cut:assert bound<lower
 if nodes:assert '' in expanded
 if a['status']=='COMPLETE_EMPTY':assert not obs and not nodes and scores.keys()=={''}
 elif a['status']=='COMPLETE_UNSUPPORTED':
  assert obs and not nodes and not scores;reached={0}
  for j in range(len(obs)):
   if j not in reached:continue
   if obs[j] in A:reached.add(j+1)
   for u in c['units']:
    if obs.startswith(u,j):reached.add(j+len(u))
  assert len(obs) not in reached
 else:assert nodes
 if a['complete']:
  assert a['exact_word_mode'] and a['mode']==best[1] and a['supported']==bool(positive) and fraction(a['winning_joint_mass'])==lower and fraction(a['global_word_joint_mass_upper_bound'])==lower
  for r in frontier.values():assert fraction(r['source_word_upper_bound'])<lower
 else:
  assert a['status']=='INCOMPLETE_EXPANSION_LIMIT' and frontier and a['mode'] is None and a['supported'] is None and a['winning_joint_mass'] is None and not a['exact_word_mode'];assert fraction(a['global_word_joint_mass_upper_bound'])==max([lower]+[fraction(r['source_word_upper_bound']) for r in frontier.values()])
 terms=paths=0
 if exhaustive:
  allpositive=[]
  for n in range(N+1):
   for chars in product(A,repeat=n):
    word=''.join(chars);s=matched_paths(word,obs,c['units'],B,c['rules'],c['background'],c['weights']);terms+=1;paths+=s['paths'];mass=ref.prior(word)*s['mass']
    if mass:allpositive.append((mass,word))
  truth=min(allpositive,key=lambda pair:(-pair[0],pair[1])) if allpositive else (F(),None)
  if a['complete']:assert truth==best
  else:assert lower<=truth[0]<=fraction(a['global_word_joint_mass_upper_bound'])
 return dict(exact_original_terms=terms,labelled_paths=paths,scored_word_checks=len(scores),scored_path_checks=pathchecks,prefix_bound_checks=boundchecks,complete=a['complete'])
