"""Prospective exact first-writing-action bounds; qualification required."""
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
   frontier=[dict(prefix=w,source_prefix_mass=p,word_joint_mass_upper_bound=-neg) for neg,w,ctx,p in sorted(heap)];lower=best['joint_mass'] if best else F();upper=max([lower]+[r['word_joint_mass_upper_bound'] for r in frontier])
   return dict(status=status,complete=complete,mode=best['word'] if complete and best else None,supported=bool(best) if complete else None,winning_joint_mass=lower if complete else None,incumbent=best,exact_word_mode=complete,no_evidence_posterior_or_confidence_claim=True,maximum_original_length=N,expansions=len(expanded),evaluations=[evaluations[w] for w in sorted(evaluations)],exact_optimality_lower_bound=lower,global_word_joint_mass_upper_bound=lower if complete else upper,search_certificate=dict(expanded=expanded,cut=cut,frontier=frontier),strict_admissible_writing_bound_pruning=True)
  if not observation:evaluate('');return finish(True,'COMPLETE_EMPTY')
  if not self._output_supported(observation):return finish(True,'COMPLETE_UNSUPPORTED')
  self._ensure_kernels(N,watch);bounded=[]
  for t in range(N+1):bounded.append(tuple(max(self.maxima[k][g][0] for k in range(t+1)) for g in range(len(self.group_representatives))))
  seeds={self.maxima[n][self.context_groups[None,None]][1] for n in range(1,N+1)}|{s for s,u in self.rules}
  if all(c in self.alphabet for c in observation):seeds.add(observation)
  for word in sorted(seeds):
   if len(word)<=N:evaluate(word)
  root=(None,None);bound_cache={};heapq.heappush(heap,(-self._writing_bound('',root,F(1),N,observation,bounded,bound_cache),'',root,F(1)))
  while heap:
   if best and -heap[0][0]<best['joint_mass']:break
   if len(expanded)>=max_expansions:return finish(False,'INCOMPLETE_EXPANSION_LIMIT')
   if watch is not None:watch('SEARCH',dict(expansions=len(expanded),frontier=len(heap),evaluations=len(evaluations)))
   neg,pre,ctx,prefix_mass=heapq.heappop(heap);ub=-neg
   if best and ub<best['joint_mass']:cut.append(dict(prefix=pre,source_prefix_mass=prefix_mass,word_joint_mass_upper_bound=ub));continue
   expanded.append(dict(prefix=pre,source_prefix_mass=prefix_mass,word_joint_mass_upper_bound=ub));evaluate(pre)
   if len(pre)==N:continue
   for c in self.alphabet:
    child=pre+c;nextctx=ctx[1],c;pm=prefix_mass*self.probabilities[ctx,c];upper=self._writing_bound(child,nextctx,pm,N,observation,bounded,bound_cache)
    if best and upper<best['joint_mass']:cut.append(dict(prefix=child,source_prefix_mass=pm,word_joint_mass_upper_bound=upper))
    else:heapq.heappush(heap,(-upper,child,nextctx,pm))
  assert best is not None,'positive source/background and reachable output require an inverse'
  return finish(True,'COMPLETE_CERTIFIED')
