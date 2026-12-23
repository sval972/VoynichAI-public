"""Exact finite source-letter alias averaging; qualification is E324.

This represents equivalent candidate descriptions, not discovered letter meanings.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import permutations
from math import factorial

def alphabet_tuple(alphabet):
 A=tuple(sorted(alphabet))
 if not A or len(set(A))!=len(A) or any(not isinstance(c,str) or len(c)!=1 for c in A):raise ValueError('distinct one-codepoint alphabet required')
 return A

def letter_permutations(alphabet):
 A=alphabet_tuple(alphabet)
 return tuple(dict(zip(A,images)) for images in permutations(A))

def validate_permutation(phi,alphabet):
 A=alphabet_tuple(alphabet)
 if set(phi)!=set(A) or set(phi.values())!=set(A) or len(set(phi.values()))!=len(A):raise ValueError('full alphabet permutation required')
 return A

def relabel_word_counts(word_counts,phi):
 A=validate_permutation(phi,phi);result={}
 for word,n in word_counts.items():
  if not isinstance(word,str) or any(c not in A for c in word) or not isinstance(n,int) or isinstance(n,bool) or n<=0:raise ValueError('positive integer counts over this alphabet required')
  result[''.join(phi[c] for c in word)]=n
 assert len(result)==len(word_counts)
 return result

def conjugate_literal_key(key,phi):
 A=validate_permutation(phi,phi)
 if set(key)!=set(A) or any(not isinstance(g,str) or len(g)!=1 for g in key.values()) or len(set(key.values()))!=len(A):raise ValueError('complete injective one-codepoint key required')
 return {phi[c]:key[c] for c in A}

@lru_cache(None)
def _orbit(word,A):
 if not isinstance(word,str) or any(c not in A for c in word):raise ValueError('word must use source alphabet')
 counts=Counter(''.join(dict(zip(A,p))[c] for c in word) for p in permutations(A));D=factorial(len(A))
 return tuple((w,F(n,D)) for w,n in sorted(counts.items()))

def word_orbit_distribution(word,alphabet):return dict(_orbit(word,alphabet_tuple(alphabet)))

def word_orbit_size(word,alphabet):
 A=alphabet_tuple(alphabet)
 if not isinstance(word,str) or any(c not in A for c in word):raise ValueError('word must use source alphabet')
 r=len(set(word));return factorial(len(A))//factorial(len(A)-r)

def rational_nonnegative(value):
 if not isinstance(value,(int,F)) or isinstance(value,bool) or value<0:raise ValueError('nonnegative exact rational required')
 return F(value)

def alias_average_word_mass(base_joint_mass,alphabet):
 A=alphabet_tuple(alphabet);result=defaultdict(F)
 for w,mass in base_joint_mass.items():
  p=rational_nonnegative(mass)
  for renamed,weight in _orbit(w,A):result[renamed]+=p*weight
 assert sum(result.values(),F())==sum((F(p) for p in base_joint_mass.values()),F())
 return dict(result)

def candidate_class_posterior(likelihoods,multiplicities):
 L=tuple(rational_nonnegative(p) for p in likelihoods);M=tuple(multiplicities)
 if not L or len(L)!=len(M) or any(not isinstance(m,int) or isinstance(m,bool) or m<1 for m in M):raise ValueError('positive integer alias multiplicities required')
 Z=sum((m*p for m,p in zip(M,L)),F())
 if not Z:return dict(supported=False,class_posterior=None,single_alias_posterior=None,normalizer=Z)
 return dict(supported=True,class_posterior=tuple(m*p/Z for m,p in zip(M,L)),single_alias_posterior=tuple(p/Z for p in L),normalizer=Z)
