"""Prospective complete multi-action word search; qualify before research use.

Individual-word channel probability sums all labelled writing paths. Exact
source continuation maxima provide admissible bounds; strict pruning preserves
lexicographic ties. Incomplete results never masquerade as modes or zero support.
"""
from fractions import Fraction as F
from functools import lru_cache
import heapq
from src.statistics.exact_one_marker_word_mode import ExactOneMarkerWordMode

class ExactBoundedWordMode(ExactOneMarkerWordMode):
 def _ensure_kernels(self,n,watch=None):
  while len(self.maxima)<=n:
   values=[];t=len(self.maxima)
   for g,ctx in enumerate(self.group_representatives):
    candidates=[]
    for c in self.alphabet:
     p,tail=self.maxima[t-1][self.context_groups[ctx[1],c]];candidates.append((self.probabilities[ctx,c]*p,c+tail));self.continuation_candidates+=1
    values.append(min(candidates,key=lambda pair:(-pair[0],pair[1])))
    if watch is not None and g%128==0:watch('KERNEL',dict(stage=t,groups=g))
   self.maxima.append(tuple(values))
 def _output_supported(self,observed):
  reached={0}
  for j in range(len(observed)):
   if j not in reached:continue
   if observed[j] in self.alphabet:reached.add(j+1)
   for u in self.units:
    if observed.startswith(u,j):reached.add(j+len(u))
  return len(observed) in reached
 def _conditional_word_probability(self,word,observed):
  n,m=len(word),len(observed);den=[];masks=[]
  for i in range(n):
   mask=tuple(r for r,(s,u) in enumerate(self.rules) if word.startswith(s,i));masks.append(mask);den.append(F(1)+len(self.units)*min(self.bound,n-i)*self.background+sum((self.weights[r] for r in mask),F()))
  @lru_cache(None)
  def suffix(i,j):
   if i==n:return F(int(j==m))
   if j==m:return F()
   total=suffix(i+1,j+1) if word[i]==observed[j] else F()
   for unit in self.units:
    if observed.startswith(unit,j):
     for k in range(1,min(self.bound,n-i)+1):total+=self.background*suffix(i+k,j+len(unit))
   for r in masks[i]:
    spelling,unit=self.rules[r]
    if observed.startswith(unit,j):total+=self.weights[r]*suffix(i+len(spelling),j+len(unit))
   return total/den[i]
  return suffix(0,0)
 def analyze_bounded_word_mode(self,observation,max_expansions=100000,watch=None):
  if not isinstance(observation,str):raise ValueError('Unicode string observation required')
  if not isinstance(max_expansions,int) or isinstance(max_expansions,bool) or max_expansions<1:raise ValueError('positive integer expansion cap required')
  N=self.bound*len(observation);evaluations={};best=None;expanded=[];cut=[];heap=[]
  def evaluate(word):
   nonlocal best
   if word in evaluations:return
   pi=self._word_prior(word);q=self._conditional_word_probability(word,observation);r=dict(word=word,source_prior=pi,channel_probability=q,joint_mass=pi*q);evaluations[word]=r
   if q and (best is None or r['joint_mass']>best['joint_mass'] or r['joint_mass']==best['joint_mass'] and word<best['word']):best=r
  def finish(complete,status):
   frontier=[dict(prefix=w,source_prefix_mass=p,source_word_upper_bound=-neg) for neg,w,ctx,p in sorted(heap)];lower=best['joint_mass'] if best else F();upper=max([lower]+[r['source_word_upper_bound'] for r in frontier])
   return dict(status=status,complete=complete,mode=best['word'] if complete and best else None,supported=bool(best) if complete else None,winning_joint_mass=lower if complete else None,incumbent=best,exact_word_mode=complete,no_evidence_posterior_or_confidence_claim=True,maximum_original_length=N,expansions=len(expanded),evaluations=[evaluations[w] for w in sorted(evaluations)],exact_optimality_lower_bound=lower,global_word_joint_mass_upper_bound=lower if complete else upper,search_certificate=dict(expanded=expanded,cut=cut,frontier=frontier),strict_source_bound_pruning_only=True)
  if not observation:evaluate('');return finish(True,'COMPLETE_EMPTY')
  if not self._output_supported(observation):return finish(True,'COMPLETE_UNSUPPORTED')
  self._ensure_kernels(N,watch);bounded=[]
  for t in range(N+1):bounded.append(tuple(max(self.maxima[k][g][0] for k in range(t+1)) for g in range(len(self.group_representatives))))
  seeds={self.maxima[n][self.context_groups[None,None]][1] for n in range(1,N+1)}|{s for s,u in self.rules}
  if all(c in self.alphabet for c in observation):seeds.add(observation)
  for word in sorted(seeds):
   if len(word)<=N:evaluate(word)
  root=(None,None);heapq.heappush(heap,(-bounded[N][self.context_groups[root]],'',root,F(1)))
  while heap:
   if best and -heap[0][0]<best['joint_mass']:break
   if len(expanded)>=max_expansions:return finish(False,'INCOMPLETE_EXPANSION_LIMIT')
   if watch is not None:watch('SEARCH',dict(expansions=len(expanded),frontier=len(heap),evaluations=len(evaluations)))
   neg,pre,ctx,prefix_mass=heapq.heappop(heap);ub=-neg
   if best and ub<best['joint_mass']:cut.append(dict(prefix=pre,source_prefix_mass=prefix_mass,source_word_upper_bound=ub));continue
   expanded.append(dict(prefix=pre,source_prefix_mass=prefix_mass,source_word_upper_bound=ub));evaluate(pre)
   if len(pre)==N:continue
   for c in self.alphabet:
    child=pre+c;nextctx=ctx[1],c;pm=prefix_mass*self.probabilities[ctx,c];upper=pm*bounded[N-len(child)][self.context_groups[nextctx]]
    if best and upper<best['joint_mass']:cut.append(dict(prefix=child,source_prefix_mass=pm,source_word_upper_bound=upper))
    else:heapq.heappush(heap,(-upper,child,nextctx,pm))
  assert best is not None,'positive source/background and reachable output require an inverse'
  return finish(True,'COMPLETE_CERTIFIED')
