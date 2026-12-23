"""Exact introduction-order probabilities for internal one-site word families."""
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import combinations

def probabilities(center,left,right):
    """Each argument is (first occupied block, multiplicity in that block)."""
    block,count=center
    others=(left,right)
    before=[n for b,n in others if b==block]
    if any(b<block for b,_ in others):
        first=Fraction()
    else:
        first=Fraction(count,count+sum(before))
    if any(b>block for b,_ in others):
        last=Fraction()
    elif not before:
        last=Fraction(1)
    elif len(before)==1:
        last=Fraction(before[0],count+before[0])
    else:
        u,v=before
        last=1-Fraction(count,count+u)-Fraction(count,count+v)+Fraction(count,count+u+v)
    expected=first-last
    variance=first+last-expected*expected
    assert 0<=first<=1 and 0<=last<=1 and first+last<=1 and variance>=0
    return first,last,variance

def change_site(a,b):
    if len(a)!=len(b) or a[0]!=b[0] or a[-1]!=b[-1]:
        return None
    sites=[i for i,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y]
    return sites[0] if len(sites)==1 else None

def wedges(words,audit=False):
    ordered=sorted(words)
    neighbors=defaultdict(list)
    if audit:
        for center in ordered:
            for other in ordered:
                if center!=other:
                    site=change_site(center,other)
                    if site is not None:
                        neighbors[center].append((other,site))
    else:
        buckets=defaultdict(list)
        for word in ordered:
            for site in range(1,len(word)-1):
                buckets[site,word[:site],word[site+1:]].append(word)
        for (site,_,_),forms in buckets.items():
            for a,b in combinations(forms,2):
                neighbors[a].append((b,site))
                neighbors[b].append((a,site))
    out=[]
    for center in ordered:
        for (a,site_a),(b,site_b) in combinations(sorted(neighbors[center]),2):
            if site_a!=site_b:
                assert change_site(a,b) is None
                out.append((center,a,b))
    return sorted(out)

def cell_key(role,word,grouped_count):
    return role,len(word),grouped_count,word[0],word[-1]

def orientation(triple,positions):
    center,a,b=(positions[w] for w in triple)
    return int(center<min(a,b))-int(center>max(a,b))

def observe_order(words,triples):
    first={}
    for i,w in enumerate(words):
        first.setdefault(w,i)
    counts=Counter(orientation(triple,first) for triple in triples)
    return [counts[1],counts[-1],counts[0]]
