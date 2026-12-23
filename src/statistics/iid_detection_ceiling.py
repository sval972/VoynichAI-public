"""Exact chi-square/Cauchy-Schwarz ceiling for a fixed finite IID experiment.

Generic probability inequality, not a new theorem or manuscript calibration.
"""
from fractions import Fraction as F
from math import isqrt

def probability_row(values,positive=False):
 if isinstance(values,(str,bytes)):raise ValueError('probability sequence required')
 try:values=tuple(values)
 except TypeError as exc:raise ValueError('probability sequence required') from exc
 if not values or any(isinstance(p,bool) or not isinstance(p,(int,F)) or p<0 or positive and p==0 for p in values) or sum(values,F())!=1:raise ValueError('exact normalized row required')
 return tuple(F(p) for p in values)

def chi_square(true_row,null_row):
 q=probability_row(true_row);p=probability_row(null_row,True)
 if len(q)!=len(p):raise ValueError('aligned observation bins required')
 return sum(((b-a)**2/a for b,a in zip(q,p)),F())

def rational_sqrt_bracket(value,scale=10**12):
 if isinstance(value,bool) or not isinstance(value,(int,F)) or value<0 or isinstance(scale,bool) or not isinstance(scale,int) or scale<1:raise ValueError('nonnegative exact value and positive integer scale required')
 value=F(value);k=isqrt(value.numerator*scale*scale//value.denominator)
 lower=F(k,scale);upper=lower if lower*lower==value else F(k+1,scale)
 assert lower*lower<=value<=upper*upper and upper-lower<=F(1,scale)
 return lower,upper

def iid_power_ceiling(true_row,null_row,n,alpha=F(1,20),scale=10**12):
 if isinstance(n,bool) or not isinstance(n,int) or n<0:raise ValueError('nonnegative integer sample count required')
 if isinstance(alpha,bool) or not isinstance(alpha,(int,F)) or not 0<=alpha<=1:raise ValueError('exact false-refusal bound required')
 delta=chi_square(true_row,null_row);product=(1+delta)**n-1;lo,hi=rational_sqrt_bracket(product,scale);tv=min(F(1),hi/2);power=min(F(1),F(alpha)+tv)
 return dict(samples=n,alpha=F(alpha),one_observation_chi_square=delta,product_chi_square=product,sqrt_scale=scale,sqrt_lower=lo,sqrt_upper=hi,total_variation_upper=tv,refusal_power_upper=power)
