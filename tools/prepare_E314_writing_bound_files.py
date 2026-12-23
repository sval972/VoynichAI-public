"""Prepare unexecuted writing-bound variant; preserve qualified E312 originals."""
from pathlib import Path
import ast
p=Path('src/statistics/exact_bounded_word_mode.py');tree=ast.parse(p.read_text(encoding='utf-8'));method=next(m for c in tree.body if isinstance(c,ast.ClassDef) for m in c.body if isinstance(m,ast.FunctionDef) and m.name=='analyze_bounded_word_mode');lines=p.read_text(encoding='utf-8').splitlines();body='\n'.join(lines[method.lineno-1:method.end_lineno]);assert body.count('strict_source_bound_pruning_only=True')==1 and body.count('-bounded[N][self.context_groups[root]]')==1 and body.count('upper=pm*bounded[N-len(child)][self.context_groups[nextctx]]')==1
body=body.replace('strict_source_bound_pruning_only=True','strict_admissible_writing_bound_pruning=True').replace('root=(None,None);heapq.heappush(heap,(-bounded[N][self.context_groups[root]],\'\',root,F(1)))','root=(None,None);bound_cache={};heapq.heappush(heap,(-self._writing_bound(\'\',root,F(1),N,observation,bounded,bound_cache),\'\',root,F(1)))').replace('upper=pm*bounded[N-len(child)][self.context_groups[nextctx]]','upper=self._writing_bound(child,nextctx,pm,N,observation,bounded,bound_cache)').replace('source_word_upper_bound','word_joint_mass_upper_bound')
header='''"""Prospective exact first-writing-action bounds; qualification required."""
from fractions import Fraction as F
import heapq
from src.statistics.exact_bounded_word_mode import ExactBoundedWordMode

class ExactWritingBoundWordMode(ExactBoundedWordMode):
 def _first_action_upper(self,prefix,n,observed):
  if not prefix:return F(1)
  if not observed:return F(1)
  allowed=min(self.bound,n);confirmed=[i for i,(s,u) in enumerate(self.rules) if prefix.startswith(s)];possible=[i for i,(s,u) in enumerate(self.rules) if len(s)>len(prefix) and len(s)<=n and s.startswith(prefix) and observed.startswith(u)]
  matching=sum(observed.startswith(u) for u in self.units);numerator=F(int(prefix[0]==observed[0]))+matching*allowed*self.background+sum((self.weights[i] for i in confirmed if observed.startswith(self.rules[i][1])),F())+sum((self.weights[i] for i in possible),F());denominator=F(1)+len(self.units)*allowed*self.background+sum((self.weights[i] for i in confirmed),F())+sum((self.weights[i] for i in possible),F());assert 0<=numerator<=denominator;return numerator/denominator
 def _writing_bound(self,prefix,ctx,prefix_mass,N,observed,bounded,cache):
  depth=len(prefix);g=self.context_groups[ctx]
  if not depth:return prefix_mass*bounded[N][g]
  if depth>=self.bound:return prefix_mass*bounded[N-depth][g]*self._first_action_upper(prefix,self.bound,observed)
  choices=[self.maxima[n-depth][g][0]*self._first_action_upper(prefix,n,observed) for n in range(depth,min(N,self.bound-1)+1)]
  if N>=self.bound:
   key=g,self.bound-depth,N-depth
   if key not in cache:cache[key]=max(self.maxima[t][g][0] for t in range(self.bound-depth,N-depth+1))
   choices.append(cache[key]*self._first_action_upper(prefix,self.bound,observed))
  return prefix_mass*max(choices)
'''
out=Path('src/statistics/exact_writing_bound_word_mode.py');assert not out.exists();out.write_text(header+body+'\n',encoding='utf-8');ast.parse(out.read_text(encoding='utf-8'))
q=Path('tools/E312_word_search_certificate_audit.py');tree=ast.parse(q.read_text(encoding='utf-8'));fun=next(f for f in tree.body if isinstance(f,ast.FunctionDef) and f.name=='audit_search');lines=q.read_text(encoding='utf-8').splitlines();audit='\n'.join(lines[fun.lineno-1:fun.end_lineno]);assert audit.count("a['strict_source_bound_pruning_only']")==1 and audit.count('bound=p*ref.bounded(ref.groups[ctx],N-len(pre))')==1
audit=audit.replace('def audit_search(','def audit_writing_search(').replace("a['strict_source_bound_pruning_only']","a['strict_admissible_writing_bound_pruning']").replace('bound=p*ref.bounded(ref.groups[ctx],N-len(pre))','bound=writing_bound(ref,c,obs,pre,p,ctx,N)').replace('source_word_upper_bound','word_joint_mass_upper_bound')
header='''"""Independent writing-aware prefix certificate; no producer helper imports."""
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
'''
out=Path('tools/E314_writing_bound_certificate_audit.py');assert not out.exists();out.write_text(header+audit+'\n',encoding='utf-8');ast.parse(out.read_text(encoding='utf-8'));print('E314 unexecuted variant/auditor prepared; originals retained')
