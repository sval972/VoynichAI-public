"""Independent writing-aware prefix certificate; no producer helper imports."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from tools.E312_word_search_certificate_audit import SourceReference
from tools.E295_forward_reference import matched_paths

@lru_cache(None)
def subset_upper(base_num,base_den,weights):
 # Independent maximum across every possible matching-rule subset. Incompatible
 # simultaneous rules are allowed here only to make a conservative upper bound.
 values=[]
 for bits in product((False,True),repeat=len(weights)):
  extra=sum((w for w,keep in zip(weights,bits) if keep),F());values.append((base_num+extra)/(base_den+extra))
 return max(values)

def first_upper(c,obs,pre,n):
 if not pre or not obs:return F(1)
 confirmed=[i for i,(s,u) in enumerate(c['rules']) if pre.startswith(s)];possible=[i for i,(s,u) in enumerate(c['rules']) if len(s)>len(pre) and len(s)<=n and s.startswith(pre) and obs.startswith(u)];k=min(c['bound'],n);num=F(int(pre[0]==obs[0]))+sum(obs.startswith(u) for u in c['units'])*k*c['background']+sum((c['weights'][i] for i in confirmed if obs.startswith(c['rules'][i][1])),F());den=F(1)+len(c['units'])*k*c['background']+sum((c['weights'][i] for i in confirmed),F());return subset_upper(num,den,tuple(c['weights'][i] for i in possible))

def writing_bound(ref,c,obs,pre,p,ctx,N):
 if not pre:return p*ref.bounded(ref.groups[ctx],N)
 choices=[];g=ref.groups[ctx];d=len(pre)
 # This audit uses every remaining length, independently of producer's range
 # aggregation/cache or its stabilized n>=B formula.
 for n in range(d,N+1):choices.append(ref.kernel(g,n-d)[0]*first_upper(c,obs,pre,n))
 return p*max(choices)
def audit_writing_search(wc,c,obs,a,reference=None,exhaustive=True):
 ref=reference or SourceReference(wc);A=ref.A;B=c['bound'];N=B*len(obs);assert a['maximum_original_length']==N and a['no_evidence_posterior_or_confidence_claim'] and a['strict_admissible_writing_bound_pruning'] and 'posterior' not in a
 def fraction(p):return p if isinstance(p,F) else F(*p)
 scores={};pathchecks=0
 for r in a['evaluations']:
  word=r['word'];assert word not in scores and len(word)<=N and all(c in A for c in word);pi=ref.prior(word);forward=matched_paths(word,obs,c['units'],B,c['rules'],c['background'],c['weights']);q=forward['mass'];pathchecks+=forward['paths'];assert 0<=q<=1 and (fraction(r['source_prior']),fraction(r['channel_probability']),fraction(r['joint_mass']))==(pi,q,pi*q);scores[word]=pi*q
 positive=[(p,w) for w,p in scores.items() if p];best=min(positive,key=lambda pair:(-pair[0],pair[1])) if positive else (F(),None);lower=fraction(a['exact_optimality_lower_bound']);assert lower==best[0]
 inc=a['incumbent'];assert (inc['word'],fraction(inc['joint_mass']))==(best[1],best[0]) if inc else best==(F(),None)
 cert=a['search_certificate'];expanded={r['prefix']:r for r in cert['expanded']};cut={r['prefix']:r for r in cert['cut']};frontier={r['prefix']:r for r in cert['frontier']};assert all(len(d)==len(cert[k]) for d,k in ((expanded,'expanded'),(cut,'cut'),(frontier,'frontier')));nodes={**expanded,**cut,**frontier};assert len(nodes)==len(expanded)+len(cut)+len(frontier) and a['expansions']==len(expanded)
 boundchecks=0
 for pre,r in nodes.items():
  assert len(pre)<=N and all(c in A for c in pre);p,ctx=ref.prefix(pre);bound=writing_bound(ref,c,obs,pre,p,ctx,N);assert fraction(r['source_prefix_mass'])==p and fraction(r['word_joint_mass_upper_bound'])==bound;boundchecks+=1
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
  for r in frontier.values():assert fraction(r['word_joint_mass_upper_bound'])<lower
 else:
  assert a['status']=='INCOMPLETE_EXPANSION_LIMIT' and frontier and a['mode'] is None and a['supported'] is None and a['winning_joint_mass'] is None and not a['exact_word_mode'];assert fraction(a['global_word_joint_mass_upper_bound'])==max([lower]+[fraction(r['word_joint_mass_upper_bound']) for r in frontier.values()])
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
