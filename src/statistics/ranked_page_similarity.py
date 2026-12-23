"""Exact squared cosine and summaries with explicit information loss."""
from fractions import Fraction
import hashlib,json,itertools

def checked(v):
    v=tuple(v)
    if not v or any(type(x) is not int or x<0 for x in v) or not any(v):raise ValueError('Require nonempty nonnegative integer nonzero count vector')
    return v

def squared_cosine(a,b):
    a,b=checked(a),checked(b)
    if len(a)!=len(b):raise ValueError('Different count-vector dimensions')
    dot=sum(x*y for x,y in zip(a,b));return Fraction(dot*dot,sum(x*x for x in a)*sum(y*y for y in b))

def encode(q):return dict(numerator=q.numerator,denominator=q.denominator)

def pair_profile(vectors):
    vectors=tuple(checked(v) for v in vectors)
    return tuple(sorted((squared_cosine(vectors[i],vectors[j]) for i in range(len(vectors)) for j in range(i+1,len(vectors))),reverse=True))

def fingerprint(profile):
    s=json.dumps([encode(q) for q in profile],sort_keys=True,separators=(',',':'))
    return hashlib.sha256(s.encode('utf-8')).hexdigest()

def ordered_stats(vectors,order,topics=None):
    order=tuple(order)
    if tuple(sorted(order))!=tuple(range(len(vectors))):raise ValueError('Order must be a permutation of all page indices')
    if len(order)<2:raise ValueError('Need at least two pages for adjacency')
    if topics is not None and len(topics)!=len(vectors):raise ValueError('Topic labels must match pages')
    adj=sum((squared_cosine(vectors[a],vectors[b]) for a,b in zip(order,order[1:])),Fraction())
    return dict(order=list(order),profile_sha256=fingerprint(pair_profile([vectors[i] for i in order])),adjacent_squared_cosine_sum=encode(adj),adjacent_squared_cosine_mean=encode(adj/(len(order)-1)),topic_switches=None if topics is None else sum(topics[a]!=topics[b] for a,b in zip(order,order[1:])))

def all_orders(vectors,topics=None):
    return [ordered_stats(vectors,p,topics) for p in itertools.permutations(range(len(vectors)))]
