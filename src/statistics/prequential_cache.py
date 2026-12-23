"""Bounded causal count cache; complete-sequence probability is exchangeable by length.

The caller supplies a normalized fixed q0 per external token length. This class
neither learns that base nor infers segmentation, word order, meaning or language.
"""
import math
from collections import Counter
from numbers import Real


def checked_token(token):
 if not isinstance(token,str) or not 1<=len(token)<=256 or any(c.isspace() or 0xd800<=ord(c)<=0xdfff for c in token):raise ValueError('One bounded literal token required')
 return token


def add_log2(a,b):
 top=max(a,b)
 if top==-math.inf:return top
 return top+math.log2(2**(a-top)+2**(b-top))


class PrequentialLengthCache:
 def __init__(self,alpha=20):
  if isinstance(alpha,bool) or not isinstance(alpha,Real) or not math.isfinite(alpha) or not 0<alpha<=10000:raise ValueError('Positive finite bounded concentration required')
  self.alpha=float(alpha);self.counts={}

 def score(self,token,base_bits):
  token=checked_token(token)
  if isinstance(base_bits,bool) or not isinstance(base_bits,Real) or not math.isfinite(base_bits) or not 0<=base_bits<=10000:raise ValueError('Finite positive-base negative log2 probability required; zero base is unsupported')
  bucket=self.counts.get(len(token),Counter());N=sum(bucket.values());n=bucket.get(token,0)
  bits=float(base_bits) if N==0 else math.log2(N+self.alpha)-add_log2(math.log2(n) if n else -math.inf,math.log2(self.alpha)-float(base_bits))
  return dict(nll_bits=bits,base_nll_bits=float(base_bits),prior_count=n,bucket_total=N,alpha=self.alpha,cache_weight=N/(N+self.alpha))

 def observe(self,token):
  token=checked_token(token);bucket=self.counts.get(len(token),Counter())
  if sum(bucket.values())>=1000000 or (token not in bucket and sum(len(z) for z in self.counts.values())>=10000):raise ValueError('Frozen cache count/type cap reached')
  if len(token) not in self.counts:self.counts[len(token)]=Counter()
  self.counts[len(token)][token]+=1

 def predict_and_observe(self,token,base_bits):
  result=self.score(token,base_bits);self.observe(token);return result

 def reset(self):self.counts.clear()

 def snapshot(self):return dict(format='length-cache-v1',alpha=self.alpha,counts=[dict(length=L,tokens=[[t,n] for t,n in sorted(c.items())]) for L,c in sorted(self.counts.items())])

 @classmethod
 def from_snapshot(cls,state):
  if not isinstance(state,dict) or set(state)!={'format','alpha','counts'} or state['format']!='length-cache-v1' or not isinstance(state['counts'],list):raise ValueError('Exact cache state format required')
  result=cls(state['alpha']);previous=0;types=0
  for row in state['counts']:
   if not isinstance(row,dict) or set(row)!={'length','tokens'} or type(row['length']) is not int or not previous<row['length']<=256 or not isinstance(row['tokens'],list) or not row['tokens']:raise ValueError('Sorted nonempty length states required')
   previous=row['length'];bucket=Counter();last=None
   for pair in row['tokens']:
    if not isinstance(pair,list) or len(pair)!=2:raise ValueError('Token/count pairs required')
    token,n=pair;checked_token(token)
    if len(token)!=previous or type(n) is not int or n<=0 or (last is not None and token<=last):raise ValueError('Unique sorted matching-length positive integer counts required')
    bucket[token]=n;last=token;types+=1
   if sum(bucket.values())>1000000 or types>10000:raise ValueError('Bounded restored cache state required')
   result.counts[previous]=bucket
  return result
