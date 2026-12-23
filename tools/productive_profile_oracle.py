"""Output-checker priors built from scalar Counter loops, not the fit constructor."""
from collections import Counter,defaultdict
from types import SimpleNamespace
from math import fsum
import numpy as np


def counts(texts,alphabet):
    index={c:i for i,c in enumerate(alphabet)};start=len(alphabet)
    total=Counter();mono=defaultdict(Counter);triples=Counter()
    for text in texts:
        a=b=start
        for char in text:
            c=index[char];total[c]+=1;mono[b][c]+=1;triples[a,b,c]+=1;a,b=b,c
    return total,mono,triples


def prior(pooled_texts,selected_texts,alphabet):
    n=len(alphabet);total,mono,_=counts(pooled_texts,alphabet)
    _,_,triples=counts(selected_texts,alphabet)
    background=[(total[c]+1)/(sum(total.values())+n) for c in range(n)]
    first=np.array([[(20*background[c]+mono[b][c])/(20+sum(mono[b].values()))
                     for c in range(n)] for b in range(n+1)])
    totals=Counter()
    for (a,b,c),value in triples.items():totals[a,b]+=value
    p=np.array([[[(20*float(first[b,c])+triples[a,b,c])/(20+totals[a,b])
                  for c in range(n)] for b in range(n+1)] for a in range(n+1)])
    entries=sorted((*key,value) for key,value in triples.items())
    columns=tuple(np.array(col,dtype=np.intp) for col in zip(*entries,strict=True))
    dense_totals=np.zeros((n+1,n+1),dtype=np.int64)
    for (a,b),value in totals.items():dense_totals[a,b]=value
    assert np.min(p)>0 and max(abs(fsum(row)-1) for plane in p for row in plane)<1e-12
    return SimpleNamespace(alphabet=tuple(alphabet),index={c:i for i,c in enumerate(alphabet)},start=n,
        count=sum(total.values()),first_rows=first,p=p,triple_a=columns[0],triple_b=columns[1],
        triple_c=columns[2],triple_counts=columns[3],triple_totals=dense_totals)
