"""Same- and reverse-order cross-line matches under fixed word allocation."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, pairwise, product


def cells(words,shape):
    last = len(words)-1
    keys = [('body',shape[w]) if 0<i<last else ('fixed',i) for i,w in enumerate(words)]
    pools = defaultdict(list)
    for key,word in zip(keys,words,strict=True):
        pools[key].append(word)
    return keys,pools


def exact_pairs(words,shape,audit=False):
    """Expected count of each ordered distinct-word pair in one line."""
    keys,pools = cells(words,shape)
    counts = defaultdict(Fraction)
    for (a,b),n in sorted(Counter(pairwise(keys)).items()):
        left,right = pools[a],pools[b]
        denom = len(left)*(len(right)-int(a==b))
        assert denom>0
        if audit:
            events = Counter((u,v) for u,v in product(left,right) if u!=v)
        else:
            events = {(u,v):c*d for u,c in Counter(left).items() for v,d in Counter(right).items() if u!=v}
        # When a==b, excluding equal words already excludes selecting the same occurrence.
        for pair,m in events.items():
            counts[pair] += Fraction(n*m,denom)
    return dict(counts)


def observed_pairs(words):
    return Counter((a,b) for a,b in pairwise(words) if a!=b)


def compare_lines(left,right):
    same = sum(x*right.get((a,b),0) for (a,b),x in left.items())
    reverse = sum(x*right.get((b,a),0) for (a,b),x in left.items())
    return same,reverse


def page_counts(lines,audit=False):
    """Sum counts between distinct lines, with no claimed line order."""
    totals = [0,0]
    if audit:
        for a,b in combinations(lines,2):
            for i,value in enumerate(compare_lines(a,b)):
                totals[i] += value
    else:
        earlier = Counter()
        for line in lines:
            for i,value in enumerate(compare_lines(line,earlier)):
                totals[i] += value
            earlier.update(line)
    return totals


def swap_witness(words,shape,other_lines,audit=False):
    _,pools = cells(list(range(len(words))),[shape[w] for w in words])
    for positions in pools.values():
        for i,j in combinations(positions,2):
            if words[i]==words[j]:
                continue
            swap = list(words)
            swap[i],swap[j] = swap[j],swap[i]
            if audit:
                starts = range(len(words)-1)
            else:
                starts = sorted({k for k in (i-1,i,j-1,j) if 0<=k<len(words)-1})
            def score(seq):
                return sum(other_lines.get((seq[k],seq[k+1]),0)-other_lines.get((seq[k+1],seq[k]),0) for k in starts)
            delta = score(swap)-score(words)
            if delta:
                return [i,j,delta]
    return None
