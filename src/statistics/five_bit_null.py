"""Exact stationary IID-letter five-bit coding null, zero per-position mean."""
from fractions import Fraction

def bit_codes(words):
 words=tuple(words)
 if not words or len(words)>32 or len(set(words))!=len(words) or any(type(w) is not str or len(w)!=5 or set(w)-{'0','1'} for w in words):raise ValueError('Unique five-bit codes required')
 a=tuple(tuple(1 if x=='1' else -1 for x in w) for w in words)
 if any(sum(w[i] for w in a)!=0 for i in range(5)):raise ValueError('Frozen uniform codebook requires zero per-position mean')
 return a

def covariance(words,h):
 a=bit_codes(words)
 if type(h) is not int or h<0:raise ValueError('Nonnegative integer lag required')
 if h>=5:return Fraction(0)
 return Fraction(sum(w[i]*w[i+h] for w in a for i in range(5-h)),5*len(a))

def variance(words,length):
 bit_codes(words)
 if type(length) is not int or length<0 or length>1000:raise ValueError('Bounded integer window required')
 return length*covariance(words,0)+2*sum(((length-h)*covariance(words,h) for h in range(1,min(length,5))),Fraction(0))

def asymptotic_slope(words):
 a=bit_codes(words)
 return Fraction(sum(sum(w)**2 for w in a),5*len(a))
