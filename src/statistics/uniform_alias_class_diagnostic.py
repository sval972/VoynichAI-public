"""Relative class confidence for equal labelled-description multiplicities.

Not a family inclusion or semantic confidence measure. The exact maximum single
description posterior is the maximum class posterior divided by its alias count.
"""
from fractions import Fraction as F
from math import prod
from src.statistics.grouped_exact_sequence_probability import GroupedExactProfiles

def uniform_alias_class_diagnostic(model,observations,alias_count=24,confidence=F(19,20)):
 if not isinstance(model,GroupedExactProfiles):raise ValueError('qualified grouped profile model required')
 if isinstance(alias_count,bool) or not isinstance(alias_count,int) or alias_count<=0:raise ValueError('positive integer alias count required')
 if model.multiplicities!=(alias_count,)*len(model.profiles):raise ValueError('uniform declared aliases required')
 if isinstance(confidence,bool) or not isinstance(confidence,(int,F)) or not 0<=confidence<=1:raise ValueError('exact confidence diagnostic threshold required')
 result=model.evaluate(observations);best=result['maximum_profile_probability'];mixture=result['sequence_probability'];counts=result['counts']
 if not best:return dict(supported=False,maximum_profile_probability=best,mixture_probability=mixture,class_posterior_max=None,single_description_posterior_max=None,ties=(),class_confident=False)
 total=len(model.profiles)*mixture;maximum=best/total;ties=[]
 for (denominator,rows),group in zip(model.groups,result['groups']):
  if F(group['maximum_numerator'],group['sequence_denominator'])!=best:continue
  for i,nums,_ in rows:
   value=prod((p**c for p,c in zip(nums,counts) if c),start=1)
   if value==group['maximum_numerator']:ties.append(i)
 assert ties and 0<maximum<=1
 return dict(supported=True,maximum_profile_probability=best,mixture_probability=mixture,class_posterior_max=maximum,single_description_posterior_max=maximum/alias_count,ties=tuple(sorted(ties)),class_confident=maximum>=confidence)
