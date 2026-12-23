"""Exact unordered-bag exception counts and order-blind support calculations."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations,permutations,product
from math import factorial,prod
from pathlib import Path
import json,random,re


def mode(c):
    if not c:return None
    winners=[w for w,n in c.items() if n==max(c.values())]
    return winners[0] if len(winners)==1 else None


def error(counts):
    return sum(sum(row.values())-max(row.values()) for row in counts.values())


def bag(w):return "".join(sorted(w))


def score(rows):
    pooled=defaultdict(Counter);local=defaultdict(Counter)
    train=defaultdict(Counter);by_role=defaultdict(Counter)
    for doc,role,w in rows:
        b=bag(w)
        pooled[b][w]+=1;local[doc,b][w]+=1
        if doc<=77:
            train[b][w]+=1;by_role[b,role][w]+=1
    den=Counter();chance=Fraction()
    for doc,role,w in rows:
        if doc<=77:continue
        b=bag(w);c=train[b];pred=mode(c);ctx=mode(by_role[b,role])
        den["held"]+=1
        chance+=Fraction(prod(factorial(n) for n in Counter(w).values()),factorial(len(w)))
        if not c:den["unseen"]+=1;continue
        den["seen"]+=1
        if len(set(w))>1:den["seen_nonconstant"]+=1
        if pred is None:den["mode_tie"]+=1
        else:den["mode_correct" if pred==w else "mode_wrong"]+=1
        if ctx is None:den["context_abstain_seen"]+=1
        else:den["context_correct" if ctx==w else "context_wrong"]+=1
        if pred is not None and w in c and c[w]<c[pred]:
            den["held_training_minority"]+=1
            if ctx==w:den["context_recovers_minority"]+=1
    return dict(all=len(rows),pooled_min=error(pooled),document_min=error(local),
                pooled_nonconstant_repeats=sum(sum(v.values()) for b,v in pooled.items()
                                               if len(set(b))>1 and sum(v.values())>1),
                within_document_nonconstant_repeats=sum(sum(v.values()) for (_,b),v in local.items()
                                               if len(set(b))>1 and sum(v.values())>1),held=den,
                uniform_distinct_permutations_expected_hits=float(chance))


def exercises():
    # Exhaust all binary order assignments on two multisets over four observations.
    choices=(("ab","ba"),("ac","ca"))
    for words in product(*[choices[0],choices[0],choices[1],choices[1]]):
        groups=defaultdict(Counter)
        for w in words:groups[bag(w)][w]+=1
        brute=min(sum(w!=dict(zip(("ab","ac"),vals))[bag(w)] for w in words) for vals in product(*choices))
        assert error(groups)==brute
    # No global letter order can produce both ab and baa as sorted words.
    # Different bags have different fixed directions.
    assert error({"ab":Counter(ab=3),"aab":Counter(baa=3)})==0
    assert error({"ab":Counter(ab=2,ba=2)})==2
    assert error({1:Counter(ab=2),2:Counter(ba=2)})==0


def historical():
    raw=Path("literature/raw/FOLGER_SONNETS/sonnets.txt").read_bytes()
    assert sha256(raw).hexdigest()=="4edceb55d15b87236a5e46069a1edf813864def60497b9fbd6afb0a6a47cdb6e"
    body=raw.decode("utf-8-sig").split("Two Sonnets from The Passionate Pilgrim")[0]
    chunks=re.split(r"(?m)^\s*(\d+)\s*$",body)
    arms=defaultdict(list);rng=random.Random(490503)
    for n,poem in zip(chunks[1::2],chunks[2::2]):
        for line in poem.splitlines():
            words=re.findall("[a-z]+(?:'[a-z]+)*",line.lower().replace("’","'"))
            for i,w in enumerate(words):
                role=int(2*i>=len(words));b=bag(w)
                # Primary external split: first 77 numbered poems vs final 77.
                fixed=b if sha256(b.encode()).digest()[0]%2 else b[::-1]
                letters=list(w);rng.shuffle(letters)
                for name,v in (("natural",w),("dictionary",fixed),("shuffle","".join(letters)),
                               ("positional_rendering",fixed if not role else fixed[::-1])):
                    arms[name].append((int(n),role,v))
    return {k:score(v) for k,v in arms.items()}


def matched(edges):
    owner={}
    def extend(s,seen):
        for b in sorted(edges[s]-seen):
            seen.add(b)
            if b not in owner or extend(owner[b],seen):owner[b]=s;return True
        return False
    for s in sorted(edges):extend(s,set())
    return len(owner)


def ceiling(roster):
    bags=defaultdict(list)
    for addr,b,shape,s,role in roster:
        if len(shape)>=2:bags[b].append((s,role))
    def feasible(b,s,r,held):
        train=[v for t,v in bags[b] if t not in held]
        m=train.count(r)
        return m>0 and 2*(m//2+1)<len(train)
    # Removing a same-role training token can change parity. Use monotone
    # necessary support, then check the exact majority condition per partition.
    potential={s for b,sites in bags.items() for s,r in sites
               if any(t!=s and v==r for t,v in sites) and sum(t!=s and v!=r for t,v in sites)>=2}
    peak=-1;best=None
    for width in range(len(potential)+1):
        for ss in combinations(sorted(potential),width):
            held=set(ss);edges=defaultdict(set);n=0
            for b,sites in bags.items():
                for s,r in sites:
                    if s in held and feasible(b,s,r,held):
                        edges[s].add(b);n+=1
            value=matched(edges)
            if (value,n)>(peak,best["occurrences"] if best else -1):
                peak=value;best=dict(sheets=ss,occurrences=n,sheet_bag_matching=value)
    return dict(searched=2**len(potential),best=best)

if __name__=="__main__":
    exercises()
    panel=json.loads(Path("results/preparation/multiset_opportunity.json").read_bytes())["roster"]
    out=dict(controls=historical(),ceilings={k:ceiling(v) for k,v in panel.items()})
    Path("results/preparation/multiset_controls.json").write_text(json.dumps(out,indent=2)+"\n")
    print(out)
