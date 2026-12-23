"""Unqualified exact full-output template bounds; register before execution."""
from fractions import Fraction as F
from src.statistics.exact_writing_bound_word_mode import ExactWritingBoundWordMode

class WordTemplateResourceLimit(RuntimeError):
 def __init__(self,counts):super().__init__('template budget exceeded before complete cover; no verified mode/support');self.counts=counts

class ExactTemplateBoundWordMode(ExactWritingBoundWordMode):
 def __init__(self,*args,max_templates=10000,max_template_states=100000,**kwargs):
  if any(not isinstance(n,int) or isinstance(n,bool) or n<1 for n in (max_templates,max_template_states)):raise ValueError('positive template/state caps required')
  super().__init__(*args,**kwargs);self.max_templates=max_templates;self.max_template_states=max_template_states;self._template_cache={};self._constrained_max_cache={}
 def _templates_for(self,observed):
  if observed in self._template_cache:return self._template_cache[observed]
  stack=[(0,(),(),(),F(1))];complete=[];states=0
  while stack:
   offset,slots,starts,labels,numerator=stack.pop();states+=1
   if states>self.max_template_states:raise WordTemplateResourceLimit(dict(states=states,complete_templates=len(complete),state_cap=self.max_template_states,template_cap=self.max_templates))
   if offset==len(observed):
    complete.append(dict(pattern=slots,starts=starts,labels=labels,numerator=numerator))
    if len(complete)>self.max_templates:raise WordTemplateResourceLimit(dict(states=states,complete_templates=len(complete),state_cap=self.max_template_states,template_cap=self.max_templates))
    continue
   i=len(slots)
   if observed[offset] in self.alphabet:stack.append((offset+1,slots+(observed[offset],),starts+(i,),labels+(('L',observed[offset],1),),numerator))
   for ui,unit in enumerate(self.units):
    if observed.startswith(unit,offset):
     for k in range(1,self.bound+1):stack.append((offset+len(unit),slots+(None,)*k,starts+(i,),labels+(('B',ui,k),),numerator*self.background))
   for ri,(spelling,unit) in enumerate(self.rules):
    if observed.startswith(unit,offset):stack.append((offset+len(unit),slots+tuple(spelling),starts+(i,),labels+(('R',ri,len(spelling)),),numerator*self.weights[ri]))
  self._template_cache[observed]=tuple(complete);return self._template_cache[observed]
 def _constrained_source_max(self,g,pattern):
  if all(c is None for c in pattern):return self.maxima[len(pattern)][g][0]
  key=g,pattern
  if key not in self._constrained_max_cache:
   ctx=self.group_representatives[g];candidates=[]
   for char in self.alphabet if pattern[0] is None else (pattern[0],):candidates.append(self.probabilities[ctx,char]*self._constrained_source_max(self.context_groups[ctx[1],char],pattern[1:]))
   self._constrained_max_cache[key]=max(candidates)
  return self._constrained_max_cache[key]
 def _template_word_upper(self,prefix,ctx,prefix_mass,N,observed,stop_at=None):
  total=F();depth=len(prefix)
  for template in self._templates_for(observed):
   slots=list(template['pattern']);n=len(slots)
   if n<depth or n>N or any(slots[i] is not None and slots[i]!=c for i,c in enumerate(prefix)):continue
   for i,c in enumerate(prefix):slots[i]=c
   den=F(1)
   for i in template['starts']:
    guaranteed=[ri for ri,(s,u) in enumerate(self.rules) if i+len(s)<=n and tuple(slots[i:i+len(s)])==tuple(s)];den*=F(1)+len(self.units)*min(self.bound,n-i)*self.background+sum((self.weights[ri] for ri in guaranteed),F())
   maximum=prefix_mass*self._constrained_source_max(self.context_groups[ctx],tuple(slots[depth:]));total+=maximum*template['numerator']/den
   if stop_at is not None and total>=stop_at:return stop_at
  return total
 def _writing_bound(self,prefix,ctx,prefix_mass,N,observed,bounded,cache):
  other=super()._writing_bound(prefix,ctx,prefix_mass,N,observed,bounded,cache)
  if not other:return F()
  return min(other,self._template_word_upper(prefix,ctx,prefix_mass,N,observed,stop_at=other))
