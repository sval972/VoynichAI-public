"""E091 candidate-only contextual order score and exact reference ranks."""
from fractions import Fraction
from hashlib import sha256
import math,statistics
from src.models.known_key_context import decode

def unigram_product(model,candidates):
 p=Fraction(1)
 for cs in candidates:p*=max(model.unigram(w) for w in cs)
 return p

def rational_hash(p):return sha256((str(p.numerator)+'/'+str(p.denominator)).encode()).hexdigest()
def normalized_log_ratio(context,unigram,n):
 if n==0:return None
 ratio=context/unigram;return (math.log(ratio.numerator)-math.log(ratio.denominator))/n

def ranks(products,unigram,n):
 assert len(products)==100
 actual=products[0];greater=sum(p>actual for p in products[1:]);equal=sum(p==actual for p in products[1:]);less=99-greater-equal;values=[normalized_log_ratio(p,unigram,n) for p in products]
 return dict(n=n,references=99,greater=greater,equal=equal,less=less,rank_numerator=1+greater+equal,rank_denominator=100,all_tied=equal==99,actual_score=values[0],reference_min=min(values[1:]) if n else None,reference_median=statistics.median(values[1:]) if n else None,reference_max=max(values[1:]) if n else None,actual_minus_reference_mean=values[0]-statistics.mean(values[1:]) if n else None)

def rank_summary(rows):
 valid=[r for r in rows if r['n']];hist={'1':0,'2-5':0,'6-10':0,'11-50':0,'51-100':0}
 for r in valid:
  k=r['rank_numerator'];label='1' if k==1 else '2-5' if k<=5 else '6-10' if k<=10 else '11-50' if k<=50 else '51-100';hist[label]+=1
 return dict(source_groups=len(rows),nonempty_groups=len(valid),all_tied=sum(r['all_tied'] for r in valid),beats_all_99=sum(r['rank_numerator']==1 for r in valid),rank_histogram=hist,median_actual_score=statistics.median(r['actual_score'] for r in valid) if valid else None,median_actual_minus_reference_mean=statistics.median(r['actual_minus_reference_mean'] for r in valid) if valid else None)
