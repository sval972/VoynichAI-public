"""Four flag categories, arbitrary dependence. No file, input or observation interface."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, permutations
from collections import defaultdict


def capacity(a,b,allow):
    # Min cut in the bipartite capacity network. Row / column masses need not match.
    return min(sum(x for i,x in enumerate(a) if not mask>>i&1)+
               sum(x for j,x in enumerate(b) if any(mask>>i&1 and allow(i,j) for i in range(4)))
               for mask in range(16))


def bounds(a,b,d,f):
    # Only the sign-qualified parts of the two measures. Both signs hold on mass d.
    s,t = sum(a),sum(b)
    if not (len(a)==len(b)==4 and min(*a,*b)>=0 and max(s,t)<=1 and
            0<d<=min(s,t) and d>=s+t-1):
        raise ValueError
    hi = capacity(a,b,f)
    no = capacity(a,b,lambda i,j:not f(i,j))
    return max(0,1-no/d),min(1,hi/d)


def single(s,t,u,v,d):
    if not (0<=u<=s<=1 and 0<=v<=t<=1 and d>0 and s+t-1<=d<=min(s,t)):
        raise ValueError
    return max(0,d-(s-u)-(t-v))/d,min(d,u,v)/d


def possible(a,b):
    # a,b contain positive-probability categories within each support.
    return {i&j for i in a for j in b}
