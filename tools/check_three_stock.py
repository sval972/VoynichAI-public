"""Stand-alone integral certificate replay, without the search implementation."""
from collections import Counter
from itertools import product
from math import ceil


def replay(c):
    words = c["words"]
    assert len(words)==len(set(words)) and all(words)
    stocks = [set(row) for row in c["stocks"]]
    assert len(stocks)==3 and len(c["cuts"])==len(words)
    assert max(map(len,stocks))==c["upper"]
    for w,cut in zip(words,c["cuts"]):
        assert len(cut)==3 and "".join(cut)==w and all(p in s for s,p in zip(stocks,cut))
    for drop in sorted({0,1,ceil(.02*len(words))}):
        lower = c["lower"].get(str(drop),c["lower"].get(drop))
        k = lower-1
        assert lower<=c["upper"]
        if k**3 < len(words)-drop:
            continue
        price = {}
        budget = [Counter(),Counter(),Counter()]
        rows = c["prices"].get(str(drop),c["prices"].get(drop))
        for w,s,p,v in rows:
            assert type(v) is int and v>=0 and 0<=s<3 and (w,s,p) not in price
            price[w,s,p] = v
            budget[s][p] += v
        charges = []
        for w in words:
            charges.append(min(price.get((w,0,w[:i]),0)+price.get((w,1,w[i:j]),0)+
                               price.get((w,2,w[j:]),0)
                               for i in range(len(w)+1) for j in range(i,len(w)+1)))
        guaranteed = sum(sorted(charges,reverse=True)[drop:])
        allowed = sum(sum(sorted(b.values(),reverse=True)[:k]) for b in budget)
        assert guaranteed>allowed
    return True


def alternate(c):
    """Test a single change of cut at equal or smaller width, most frequent first."""
    usage = [Counter(p[s] for p in c["cuts"]) for s in range(3)]
    for i in sorted(range(len(c["words"])),key=lambda i:(-c["counts"][i],c["words"][i])):
        w,old = c["words"][i],c["cuts"][i]
        for a in range(len(w)+1):
            for b in range(a,len(w)+1):
                new = (w[:a],w[a:b],w[b:])
                if tuple(old)==new:
                    continue
                sizes = [len(freq)+(p not in freq)-(p!=q and freq[q]==1)
                         for freq,p,q in zip(usage,new,old)]
                if max(sizes)==c["upper"]:
                    return dict(word=w,count=c["counts"][i],old=old,new=new,sizes=sizes)


def brute(words,k):
    """Enumerate assignments of cuts on tiny words, without any heuristic."""
    choices = [[(w[:a],w[a:b],w[b:]) for a in range(len(w)+1) for b in range(a,len(w)+1)]
               for w in words]
    return any(all(len({c[s] for c in trial})<=k for s in range(3)) for trial in product(*choices))
