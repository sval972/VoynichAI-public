"""Two-line passage matching invariant to a separate bijection on every passage."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb, factorial, prod
from random import Random
import re


def frames(rows):
    """Adjacent, uniquely numbered rows only. Keep the last six retained words."""
    candidates = defaultdict(list)
    for (g,p,k),words in sorted(rows.items()):
        m = re.fullmatch(re.escape(p)+r"\.(?:([A-Za-z]+)\.)?([1-9][0-9]*)(?:[,:].*)?", k)
        if m:
            candidates[g,p,int(m[2])].append((m[1] or "",k,tuple(words[-6:])))
    eligible = {key:items[0] for key,items in candidates.items() if len(items)==1 and len(items[0][2])==6}
    lines = {}
    pairs = {}
    for (g,p,n),(kind,k,w) in sorted(eligible.items()):
        neighbor = eligible.get((g,p,n+1))
        if neighbor is None or neighbor[0]!=kind:
            continue
        other = neighbor[1]
        lines[g,p,k] = w
        lines[g,p,other] = neighbor[2]
        pairs[g,p,k,other] = ((g,p,k),(g,p,other))
    return lines,pairs


def code(words,audit):
    if audit:
        first = [words.index(w) for w in words]
        ranks = {p:i for i,p in enumerate(sorted(set(first)))}
        return tuple(ranks[p] for p in first)
    mapping = {}
    return tuple(mapping.setdefault(w,len(mapping)) for w in words)


def margins(words):
    first,second = Counter(words[:6]),Counter(words[6:])
    return tuple(sorted((first[w],second[w]) for w in first.keys()|second.keys()))


def rich(profile):
    return 12-len(profile)>=3 and sum(a+b>=2 for a,b in profile)>=2


def chance(profile,audit=False):
    choices = prod(factorial(n) for n in Counter(profile).values())
    if audit:
        possibilities = 1
        for row in zip(*profile):
            left = sum(row)
            for count in row:
                possibilities *= comb(left,count)
                left -= count
        return Fraction(choices, possibilities)
    arrangements = factorial(6)**2
    return Fraction(choices*prod(factorial(a)*factorial(b) for a,b in profile),arrangements)


def cross_pairs(keys):
    return comb(len(keys),2)-sum(comb(n,2) for n in Counter(k[0] for k in keys).values())


def scan(lines,pairs,audit,nperm=199):
    shapes = {}
    strata = defaultdict(list)
    rich_pairs = {}
    for k,(a,b) in pairs.items():
        words = lines[a]+lines[b]
        profile = margins(words)
        if rich(profile):
            shapes[k] = code(words,audit)
            strata[profile].append(k)
            rich_pairs[k] = a,b
    expected = sum((chance(s,audit)*cross_pairs(keys) for s,keys in strata.items()),Fraction())
    bins = defaultdict(list)
    for k,s in shapes.items():
        bins[s].append(k)
    hits = {tuple(sorted((a,b))) for ks in bins.values() for a,b in combinations(ks,2) if a[0]!=b[0]}
    null = []
    # The two windows meeting on a line see exactly the same shuffled line.
    participants = sorted({i for a,b in rich_pairs.values() for i in (a,b)})
    for i in range(nperm):
        rng = Random(23020000+i)
        tmp = {}
        for key in participants:
            w = list(lines[key])
            rng.shuffle(w)
            tmp[key] = tuple(w)
        trials = defaultdict(list)
        for key,(a,b) in rich_pairs.items():
            trials[code(tmp[a]+tmp[b],audit)].append(key)
        null.append(sum(cross_pairs(keys) for keys in trials.values()))
    tail = (1+sum(n>=len(hits) for n in null))/(1+nperm)
    support = len({k[0] for k in shapes})
    return shapes,hits,dict(frames=len(pairs),rich=len(shapes),groups=support,comparisons=cross_pairs(shapes),
                            compatible_margins=sum(cross_pairs(keys) for keys in strata.values()),
                            hits=len(hits),expected=[expected.numerator,expected.denominator],permuted=null,tail=tail,
                            surplus=len(hits)>=5 and tail<=.01 and support>=8 and len(shapes)>=30)


def positive(source,target,target_frames):
    # A true frame with insufficient target recurrence cannot be recognized.
    where = Counter(target.values())
    matched = [k for k in source if k in target_frames]
    exact = [k for k in matched if target.get(k)==source[k]]
    unique = [k for k in exact if where[source[k]]==1]
    return dict(source_rich=len(source),eligible_same_location=len(matched),groups=len({k[0] for k in matched}),
                exact=len(exact),unique=len(unique),sensitive=len(matched)>=20 and len({k[0] for k in matched})>=8 and 2*len(exact)>=len(matched))
