"""Exact categorical sequence sums grouped by integer row denominators.

Grouping changes arithmetic only. Counts encode an ordered IID sequence
probability without a multinomial coefficient; description weights are retained.
"""
from fractions import Fraction as F
from math import lcm,prod,log2
from hashlib import sha256
from src.statistics.finite_profile_inference import validate_profiles

class GroupedExactProfiles:
 def __init__(self,profiles,multiplicities=None):
  self.profiles=validate_profiles(profiles);self.width=len(self.profiles[0]);self.multiplicities=tuple(multiplicities if multiplicities is not None else (1,)*len(self.profiles))
  if len(self.multiplicities)!=len(self.profiles) or any(isinstance(m,bool) or not isinstance(m,int) or m<=0 for m in self.multiplicities):raise ValueError('positive integer description multiplicities required')
  self.total_multiplicity=sum(self.multiplicities);groups={}
  for i,row in enumerate(self.profiles):
   denominator=lcm(*(p.denominator for p in row));numerators=tuple(p.numerator*(denominator//p.denominator) for p in row);assert sum(numerators)==denominator
   groups.setdefault(denominator,[]).append((i,numerators,self.multiplicities[i]))
  self.groups=tuple((denominator,tuple(rows)) for denominator,rows in sorted(groups.items()))
 def counts(self,observations):
  obs=tuple(observations)
  if any(isinstance(i,bool) or not isinstance(i,int) or not 0<=i<self.width for i in obs):raise ValueError('observation outside bins')
  return tuple(obs.count(i) for i in range(self.width))
 def evaluate(self,observations):
  counts=self.counts(observations);n=sum(counts);weighted=F();maximum=F();group_rows=[]
  for denominator,rows in self.groups:
   den=denominator**n;values=tuple(prod((v**c for v,c in zip(nums,counts) if c),start=1) for _,nums,_ in rows);summed=sum(weight*v for (_,_,weight),v in zip(rows,values));best=max(values);weighted+=F(summed,den);maximum=max(maximum,F(best,den));group_rows.append(dict(denominator=denominator,profile_indices=tuple(i for i,_,_ in rows),weighted_numerator=summed,maximum_numerator=best,sequence_denominator=den))
  return dict(sequence_probability=weighted/self.total_multiplicity,maximum_profile_probability=maximum,counts=counts,sequence_length=n,groups=tuple(group_rows))

def fraction_receipt(p):
 if isinstance(p,bool) or not isinstance(p,(int,F)) or p<0:raise ValueError('nonnegative exact rational required')
 p=F(p);nb=(p.numerator.bit_length()+7)//8;db=(p.denominator.bit_length()+7)//8;h=sha256();h.update(b'VRF1');h.update(nb.to_bytes(8,'big'));h.update(p.numerator.to_bytes(nb,'big'));h.update(db.to_bytes(8,'big'));h.update(p.denominator.to_bytes(db,'big'))
 return dict(encoding='VRF1_unsigned_big_endian_length8_normalized_Fraction',sha256=h.hexdigest(),numerator_bits=p.numerator.bit_length(),denominator_bits=p.denominator.bit_length(),display_log2_probability=log2(p.numerator)-log2(p.denominator) if p else None)
