"""Stateless four-way reader. Each input contains exactly one opaque offer."""
from collections import Counter
from fractions import Fraction as F

METHODS = ("paired", "length_frequency", "centrality", "deranged")


def signatures(bags):
    result = Counter()
    for j, bag in enumerate(bags):
        for word in set(bag):
            result[word] |= 1 << j
    return result


def correspondence(left, right, query, options):
    """Each source word votes once, dividing its evidence among matching seed types."""
    src, dst = signatures(left), signatures(right)
    stock = Counter(dst.values())
    active = Counter(src[w] for w in set(query) if w in src)
    weight = {sig: F(n, sig.bit_count() * stock[sig] * len(set(query)))
              for sig, n in active.items() if stock[sig]}
    return {label: sum((weight.get(dst[w], F(0)) for w in set(bag)), F(0))
            for label, bag in options.items()}


def features(bag, counts, k):
    return len(bag), F(sum(counts[w] for w in bag), k * len(bag))


def distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def evaluate(packet):
    if set(packet) != {"seeds","query","offers","derangement"}:
        raise ValueError("Unexpected reader fields")
    left, right = map(list, zip(*packet["seeds"]))
    k = len(left)
    order, query, opts = packet["derangement"], packet["query"], packet["offers"]
    if k not in (2,4,8) or len(opts)!=4 or sorted(order)!=list(range(k)) or any(i==j for i,j in enumerate(order)):
        raise ValueError("Invalid design geometry")
    bags = [*left, *right, query, *opts.values()]
    if not all(isinstance(b,list) and b and all(isinstance(x,str) and x for x in b) for b in bags):
        raise ValueError("Invalid bag")
    ls, rs = Counter(w for b in left for w in b), Counter(w for b in right for w in b)
    qlen,qfreq = features(query, ls, k)
    delta = sum(features(b,rs,k)[1]-features(a,ls,k)[1] for a,b in zip(left,right))/k
    anticipated = (F(qlen*rs.total(),ls.total()), qfreq+delta)
    target = {label:features(b,rs,k) for label,b in opts.items()}
    by_method = {
        "paired": correspondence(left,right,query,opts),
        "deranged": correspondence(left,[right[i] for i in order],query,opts),
        "length_frequency": {c:1/(1+distance(v,anticipated)) for c,v in target.items()},
        "centrality": {c:1/(1+sum(distance(v,w) for w in target.values())/3) for c,v in target.items()}
    }
    out = {}
    for method, scores in by_method.items():
        ordered = sorted(scores.values(),reverse=True)
        out[method] = {"top":sorted(c for c,s in scores.items() if s==ordered[0]),
                       "margin":str(ordered[0]-ordered[1]), "zero":ordered[0]==0,
                       "scores":{c:str(s) for c,s in scores.items()}}
    equal_bags = [[c,d] for i,c in enumerate(opts) for d in list(opts)[i+1:] if Counter(opts[c])==Counter(opts[d])]
    return dict(readings=out, equal_bags=equal_bags)
