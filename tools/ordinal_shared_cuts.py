"""Construct co-used splits by full candidate incidence, independent of earlier greedy paths."""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ordinal_rendering_bounds import practice, stats, ideal


def shared(fields):
    W=sorted(set(fields))
    cuts={w:[(w,)]+[(w[:i],w[i:]) for i in range(1,len(w))] for w in W}
    universe={a for choices in cuts.values() for x in choices for a in x}
    count=Counter(t for w in W for t in {x for p in cuts[w] for x in p})
    def share(p):
        return sum(Fraction(1,count[x]) for x in set(p))
    menus=[{w:(w,) for w in W}]
    for order in [sorted(universe,key=lambda x:(count[x],-len(x),x)),
                  sorted(universe,key=lambda x:(-len(x),count[x],x)),[]]:
        pieces=set(universe)
        for x in order:
            pieces.remove(x)
            if not all(any(all(t in pieces for t in p) for p in cuts[w]) for w in W):
                pieces.add(x)
        menus.append({w:min((p for p in cuts[w] if set(p)<=pieces),
                            key=lambda p:(share(p),len(p),p)) for w in W})
    # Additional grammar construction for leading punctuation and tens.
    def split(w):
        i=len(w)-len(w.lstrip('.'))
        while i<len(w) and w[i]=='x':
            i+=1
        return (w[:i],w[i:]) if 0<i<len(w) else (w,)
    menus.append({w:split(w) for w in W})
    results=[]
    for menu in menus:
        assert set(menu)==set(W)
        b,f,l=stats(menu)
        assert set(W)<={a+c for a,c in product({''}|{s for p in menu.values() for s in p},repeat=2)}
        results.append((b,f+l))
    return min(a for a,b in results),min(b for a,b in results)


if __name__=='__main__':
    assert __debug__
    for kind in ('add','sub','either'):
        for j,o in product(range(2),repeat=2):
            print(kind,j,o,shared(ideal(kind,j,o)))
    for label,words in zip(('R','M'),practice()):
        for mode in ('raw','atom','plain','fold'):
            if mode=='atom':
                data={w.replace('<<o>>','!') for w in words}
            elif mode in ('plain','fold'):
                data={w.replace('<<o>>','').replace('.','') for w in words}
                if mode=='fold':
                    data={s.replace('j','i') for s in data}
            else:
                data=set(words)
            print(label,mode,len(data),shared(data))
