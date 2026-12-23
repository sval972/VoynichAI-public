"""Unexecuted binary64 log-domain candidate; numerical qualification required.

Original exact E295/E297/E303 kernels and all probabilities remain separate.
"""
from collections import defaultdict
from fractions import Fraction as F
from math import log,log1p,exp,isfinite,inf
from src.statistics.compact_source_reverse_evidence import CompactSourceReverseEvidence
from src.statistics.reverse_open_spelling_evidence import ReverseEvidenceResourceLimit

class LogEvidenceNumericalError(RuntimeError):pass

def rational_log(p):
 p=F(p)
 if p<=0:raise LogEvidenceNumericalError('positive exact rational required')
 value=log1p(float((p.numerator-p.denominator)/F(p.denominator))) if p.numerator<=p.denominator and p.numerator*2>=p.denominator else log(p.numerator)-log(p.denominator)
 if not isfinite(value):raise LogEvidenceNumericalError('nonfinite positive probability logarithm')
 return value

def logadd(a,b):
 if a==-inf:return b
 if b==-inf:return a
 if not isfinite(a) or not isfinite(b):raise LogEvidenceNumericalError('nonfinite supported logmass')
 high=max(a,b);value=high+log1p(exp(-abs(a-b)))
 if not isfinite(value):raise LogEvidenceNumericalError('logmass overflow')
 return value

class _ConditionalMoment:
 def __init__(self,mass=-inf,events=None):self.mass=mass;self.events={} if events is None else events
 def scaled(self,factor):
  value=self.mass+factor
  if self.mass!=-inf and not isfinite(value):raise LogEvidenceNumericalError('nonfinite scaled supported mass')
  # Persistent sharing is safe: add/action replace dictionaries rather than
  # modifying an event dictionary shared by another contribution.
  return _ConditionalMoment(value,self.events)
 def add(self,other):
  if other.mass==-inf:return
  if self.mass==-inf:self.mass=other.mass;self.events=other.events;return
  total=logadd(self.mass,other.mass);a=exp(self.mass-total);b=exp(other.mass-total)
  self.events={k:a*self.events.get(k,0.)+b*other.events.get(k,0.) for k in self.events.keys()|other.events.keys()};self.mass=total
  if any(not isfinite(v) or v<0 for v in self.events.values()):raise LogEvidenceNumericalError('invalid conditional moment')
 def action(self,factor,context,rule=None,background=None,literal=False):
  out=self.scaled(factor);events=dict(out.events);keys=[('C',context)]
  if rule is not None:keys.append(('R',rule))
  if background is not None:keys.append(('B',background))
  if literal:keys.append(('L',0))
  for key in keys:events[key]=events.get(key,0.)+1.
  out.events=events;return out

class LogDomainReverseEvidence(CompactSourceReverseEvidence):
 def __init__(self,*args,**kwargs):
  super().__init__(*args,**kwargs)
  unique={p:rational_log(p) for p in {p for row in self.probabilities.rows for p in row}}
  self.log_rows=tuple(tuple(unique[p] for p in row) for row in self.probabilities.rows)
  self.log_denominators={}
 def _log_probability(self,context,token):return self.log_rows[self.probabilities.context_rows[context]][self.probabilities.token_columns[token]]
 def _prepend_log(self,state,char):
  node,head=state
  factor=0. if not head else self._log_probability((char,head[0]),None if len(head)==1 else head[1])
  return (self.automaton.transition(node,char),(char,*head[:1])),factor
 def _boundary_log(self,head):
  if not head:return self._log_probability((None,None),None)
  first=self._log_probability((None,None),head[0])
  return first+self._log_probability((None,head[0]),None if len(head)==1 else head[1])
 def analyze(self,observed,moments=True):
  if not isinstance(observed,str) or not isinstance(moments,bool):raise ValueError('string observation and boolean moment option required')
  cells=[dict() for _ in range(len(observed)+1)];cells[0][0,0,()]=_ConditionalMoment(0.) if moments else 0.
  states=1;growth_states=0;length_mass={};total=_ConditionalMoment() if moments else -inf
  for j,cell in enumerate(cells):
   if j==len(observed):
    for (length,node,head),value in cell.items():
     factor=self._boundary_log(head);mass=value.mass if moments else value;length_mass[length]=logadd(length_mass.get(length,-inf),mass+factor)
     if moments:total.add(value.scaled(factor))
     else:total=logadd(total,value+factor)
    continue
   remaining=len(observed)-j;matching=[(ui,unit) for ui,unit in enumerate(self.units) if len(unit)<=remaining and observed.endswith(unit,0,remaining)];incoming=defaultdict(dict)
   for (length,node,head),value in cell.items():incoming[length][node,head]=value
   for length,initial in sorted(incoming.items()):
    grown=initial
    for k in range(1,self.bound+1):
     extended={}
     for state,path in grown.items():
      for char in self.alphabet:
       newstate,factor=self._prepend_log(state,char);contribution=path.scaled(factor) if moments else path+factor
       if newstate not in extended:
        growth_states+=1
        if growth_states>self.max_growth_states:raise ReverseEvidenceResourceLimit('growth-state cap; evidence incomplete')
        extended[newstate]=contribution
       elif moments:extended[newstate].add(contribution)
       else:extended[newstate]=logadd(extended[newstate],contribution)
     grown=extended
     for (newnode,newhead),path in grown.items():
      mask=self.automaton.outputs[newnode];available=min(self.bound,length+k);context=available,mask
      if context not in self.log_denominators:self.log_denominators[context]=rational_log(F(1)+len(self.units)*available*self.background+sum((self.weights[ri] for ri in mask),F()))
      den=self.log_denominators[context];options=[]
      for ui,unit in matching:options.append((len(unit),self.background,None,ui*self.bound+k-1,False))
      for ri in mask:
       spelling,unit=self.rules[ri]
       if len(spelling)==k and len(unit)<=remaining and observed.endswith(unit,0,remaining):options.append((len(unit),self.weights[ri],ri,None,False))
      if k==1 and newhead[0]==observed[remaining-1]:options.append((1,F(1),None,None,True))
      for emitted,numerator,rule,bg,literal in options:
       target=cells[j+emitted];key=length+k,newnode,newhead;factor=rational_log(numerator)-den
       contribution=path.action(factor,context,rule,bg,literal) if moments else path+factor
       if key not in target:
        states+=1
        if states>self.max_states:raise ReverseEvidenceResourceLimit('action-state cap; evidence incomplete')
        target[key]=contribution
       elif moments:target[key].add(contribution)
       else:target[key]=logadd(target[key],contribution)
  logZ=total.mass if moments else total;supported=logZ!=-inf
  if supported and not isfinite(logZ):raise LogEvidenceNumericalError('nonfinite supported final log evidence')
  lengths={n:exp(p-logZ) for n,p in sorted(length_mass.items())} if supported else {};display=exp(logZ) if supported else 0.
  result=dict(log_evidence=logZ if supported else None,evidence_display=display,evidence_display_underflow=supported and display==0.,supported=supported,complete=True,action_states=states,growth_states=growth_states,observation_derived_maximum_length=self.bound*len(observed),length_posterior=lengths,length_posterior_log={n:p-logZ for n,p in sorted(length_mass.items())} if supported else {},length_display_underflows=[n for n,p in lengths.items() if p==0.],supplied_source_and_literal_identities=True,no_word_mode=True,arithmetic='BINARY64_LOG_APPROXIMATE_NOT_EXACT',no_state_or_path_pruning=True)
  if moments:
   events=total.events if supported else {};result.update(chosen_rules=tuple(events.get(('R',i),0.) for i in range(len(self.rules))),chosen_background=tuple(events.get(('B',i),0.) for i in range(len(self.units)*self.bound)),context_counts={key[1]:value for key,value in events.items() if key[0]=='C'},chosen_literals=events.get(('L',0),0.))
  return result
