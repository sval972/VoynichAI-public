"""Proper predictive references averaging training previous-word frequencies.

Match the observed previous word's length and last character. If that context
has no training support, BOTH local and pool predictions revert to ENDING.
This is a predictor comparison, not exchangeability or causal identification.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from src.statistics.causal_token_edit_probability import validate_word,CausalTokenEditModel,EndingContextModel

class CausalContextPoolPredictor:
 def __init__(self,ending,edit,previous_training_words,weight=F(1,4)):
  if not isinstance(ending,EndingContextModel) or not isinstance(edit,CausalTokenEditModel) or not ending.fitted or not edit.fitted:raise ValueError('qualified fitted models required')
  if ending.alphabet!=edit.alphabet:raise ValueError('identical surface alphabets required')
  if isinstance(weight,bool) or not isinstance(weight,(int,F)) or not 0<=weight<=1:raise ValueError('exact probability mixture weight required')
  if isinstance(previous_training_words,(str,bytes)):raise ValueError('word sequence required')
  try:words=tuple(previous_training_words)
  except TypeError as exc:raise ValueError('word sequence required') from exc
  if not words:raise ValueError('nonempty previous-word fitting pool required')
  for word in words:validate_word(word,edit.alphabet)
  self.ending=ending;self.edit=edit;self.alphabet=edit.alphabet;self.weight=F(weight);self.training_words=words;self.frequencies=Counter(words);self.strata=defaultdict(Counter);self.cache={}
  for word,n in self.frequencies.items():self.strata[len(word),word[-1] if word else '$'][word]+=n
 def support(self,previous):
  validate_word(previous,self.alphabet);key=len(previous),previous[-1] if previous else '$';counts=self.strata.get(key,{})
  return dict(previous_length=key[0],previous_ending=key[1],matched=bool(counts),branch='MATCHED' if counts else 'BOTH_ENDING_FALLBACK',pool_occurrences=sum(counts.values()),pool_distinct_words=len(counts),previous_in_training_pool=previous in self.frequencies,word_frequencies=dict(sorted(counts.items())))
 def _edit_probability(self,previous,target,prefix):
  key=previous,target,prefix
  if key not in self.cache:self.cache[key]=self.edit.prefix_probability(previous,target) if prefix else self.edit.word_probability(previous,target)
  return self.cache[key]
 def probabilities(self,previous,target,prefix=False):
  if not isinstance(prefix,bool):raise ValueError('explicit boolean prefix flag required')
  validate_word(previous,self.alphabet);validate_word(target,self.alphabet);support=self.support(previous);base=self.ending.prefix_probability(previous,target) if prefix else self.ending.word_probability(previous,target)
  if not support['matched']:return dict(support=support,ENDING=base,LOCAL=base,POOL=base,actual_edit=None,pooled_edit=None)
  actual=self._edit_probability(previous,target,prefix);pooled=sum((n*self._edit_probability(word,target,prefix) for word,n in support['word_frequencies'].items()),F())/support['pool_occurrences'];local=(1-self.weight)*base+self.weight*actual;reference=(1-self.weight)*base+self.weight*pooled
  return dict(support=support,ENDING=base,LOCAL=local,POOL=reference,actual_edit=actual,pooled_edit=pooled)
