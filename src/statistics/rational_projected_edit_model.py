"""Proper rational evaluation of final, numerically fitted parameter rows.

This projects binary64 rows, not posterior path counts or the fitted objective.
The scored word law reuses the qualified E336/E337 path and pool calculators.
"""
from fractions import Fraction as F
from math import isfinite
from src.statistics.causal_token_edit_probability import CausalTokenEditModel,INTERIOR,END
class RowProjectionError(RuntimeError):pass
class RationalProjectedEditModel(CausalTokenEditModel):
 def __init__(self,numerical_rows,alphabet='ab'):
  super().__init__(alphabet);labels={'INTERIOR':INTERIOR,'END':END,'INSERT':tuple(self.alphabet),'SUBSTITUTE':tuple(self.alphabet)}
  if not isinstance(numerical_rows,dict) or set(numerical_rows)!=set(labels):raise ValueError('four numerical rows required')
  self.projected_rows={};self.projection_receipt={}
  for r,keys in labels.items():
   values=numerical_rows[r]
   if not isinstance(values,dict) or set(values)!=set(keys) or any(isinstance(v,bool) or not isinstance(v,float) or not isfinite(v) or v<=0 for v in values.values()):raise ValueError('complete positive binary64 row')
   raw={k:F(values[k]) for k in keys};total=sum(raw.values(),F());ratio=1/total
   if abs(ratio-1)>F(1,10**12):raise RowProjectionError('row projection changes elements beyond frozen relative bound')
   self.projected_rows[r]={k:v/total for k,v in raw.items()};self.projection_receipt[r]=dict(numerical_values=dict(values),raw_rational_values=raw,raw_row_sum=total,projected_over_raw_ratio=ratio)
  self.fitted=True
 def action_probability(self,position,action):
  if position not in ('INTERIOR','END') or action not in self.projected_rows[position]:raise ValueError('valid action context required')
  return self.projected_rows[position][action]
 def emission_probability(self,action,character):
  if action not in ('INSERT','SUBSTITUTE') or character not in self.alphabet:raise ValueError('valid emission context required')
  return self.projected_rows[action][character]
 def fit(self,*args,**kwargs):raise ValueError('projection is evaluation only, cannot refit')
