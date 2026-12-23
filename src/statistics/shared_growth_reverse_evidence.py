"""Prospective shared-growth exact evidence; unqualified until E297 audit.

Group incoming action cells by suffix length before growing the next block.
Distributivity of probability/first-moment addition preserves every labelled path.
The original E295 implementation remains unchanged.
"""
from collections import defaultdict
from fractions import Fraction as F
from src.statistics.reverse_open_spelling_evidence import ReverseOpenSpellingEvidence,ReverseEvidenceResourceLimit

class SharedGrowthReverseEvidence(ReverseOpenSpellingEvidence):
 def analyze(self,observed,moments=True):
  if not isinstance(observed,str) or not isinstance(moments,bool):raise ValueError('string observation and boolean moment option required')
  cells=[dict() for _ in range(len(observed)+1)]
  cells[0][0,0,()]=self._empty() if moments else F(1)
  if moments:cells[0][0,0,()].mass=F(1)
  states=1;growth_states=0;length_mass=defaultdict(F);total=self._empty() if moments else F()
  for j,cell in enumerate(cells):
   if j==len(observed):
    for (length,node,head),value in cell.items():
     factor=self._boundary(head);mass=value.mass if moments else value;length_mass[length]+=mass*factor
     if moments:total.add(value.scaled(factor))
     else:total+=mass*factor
    continue
   remaining=len(observed)-j
   matching=[(ui,unit) for ui,unit in enumerate(self.units) if len(unit)<=remaining and observed.endswith(unit,0,remaining)]
   incoming=defaultdict(dict)
   for (length,node,head),value in cell.items():incoming[length][node,head]=value
   for length,initial in sorted(incoming.items()):
    grown=initial
    for k in range(1,self.bound+1):
     extended={}
     for state,path in grown.items():
      for char in self.alphabet:
       newstate,factor=self._prepend(state,char);contribution=path.scaled(factor) if moments else path*factor
       if newstate not in extended:
        growth_states+=1
        if growth_states>self.max_growth_states:raise ReverseEvidenceResourceLimit('growth-state cap; evidence incomplete')
        extended[newstate]=contribution
       elif moments:extended[newstate].add(contribution)
       else:extended[newstate]+=contribution
     grown=extended
     for (newnode,newhead),path in grown.items():
      mask=self.automaton.outputs[newnode];available=min(self.bound,length+k)
      denominator=F(1)+len(self.units)*available*self.background+sum((self.weights[ri] for ri in mask),F());context=available,mask;options=[]
      for ui,unit in matching:options.append((len(unit),self.background,None,ui*self.bound+k-1,False))
      for ri in mask:
       spelling,unit=self.rules[ri]
       if len(spelling)==k and len(unit)<=remaining and observed.endswith(unit,0,remaining):options.append((len(unit),self.weights[ri],ri,None,False))
      if k==1 and newhead[0]==observed[remaining-1]:options.append((1,F(1),None,None,True))
      for emitted,numerator,rule,bg,literal in options:
       target=cells[j+emitted];key=length+k,newnode,newhead
       contribution=path.action(numerator/denominator,context,rule,bg,literal) if moments else path*numerator/denominator
       if key not in target:
        states+=1
        if states>self.max_states:raise ReverseEvidenceResourceLimit('action-state cap; evidence incomplete')
        target[key]=contribution
       elif moments:target[key].add(contribution)
       else:target[key]+=contribution
  evidence=total.mass if moments else total
  result=dict(evidence=evidence,supported=bool(evidence),complete=True,action_states=states,growth_states=growth_states,observation_derived_maximum_length=self.bound*len(observed),length_posterior={n:p/evidence for n,p in sorted(length_mass.items())} if evidence else {},supplied_source_and_literal_identities=True,no_word_mode=True)
  if moments:result.update(chosen_rules=tuple(n/evidence if evidence else F() for n in total.rules),chosen_background=tuple(n/evidence if evidence else F() for n in total.background),context_counts={key:n/evidence for key,n in total.contexts.items()} if evidence else {},chosen_literals=total.literal/evidence if evidence else F())
  return result
