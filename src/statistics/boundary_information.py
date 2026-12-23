"""Finite-count information and explicit word-order signatures; no corpus I/O."""
from collections import Counter,defaultdict
import math

def _events(counts):
    if not counts or not counts[0] or any(len(r)!=len(counts[0]) for r in counts):raise ValueError('Nonempty rectangular counts required')
    if any(type(n) is not int or n<0 for r in counts for n in r):raise ValueError('Nonnegative integer counts required')
    events=[(i,j,n) for i,row in enumerate(counts) for j,n in enumerate(row) if n]
    if not events:raise ValueError('Positive total required')
    return events

def _information(events,left,right,condition=lambda i,j:None):
    groups=defaultdict(Counter);total=sum(n for _,_,n in events)
    for i,j,n in events:groups[condition(i,j)][(left(i,j),right(i,j))]+=n
    terms=[]
    for pairs in groups.values():
        a=Counter();b=Counter();N=sum(pairs.values())
        for (x,y),n in pairs.items():a[x]+=n;b[y]+=n
        terms.extend((n/total)*math.log2((n*N)/(a[x]*b[y])) for (x,y),n in pairs.items())
    return math.fsum(terms)

def information_decomposition(counts,row_classes,column_classes):
    e=_events(counts)
    if len(row_classes)!=len(counts) or len(column_classes)!=len(counts[0]) or any(type(c) is not int for c in list(row_classes)+list(column_classes)):raise ValueError('Integer deterministic class maps required')
    C=lambda i,j:row_classes[i];D=lambda i,j:column_classes[j]
    total=_information(e,lambda i,j:i,lambda i,j:j);coarse=_information(e,C,D)
    mixed_x_to_D=_information(e,lambda i,j:i,D,C)
    mixed_C_to_y=_information(e,C,lambda i,j:j,D)
    within=_information(e,lambda i,j:i,lambda i,j:j,lambda i,j:(C(i,j),D(i,j)))
    return dict(total=total,coarse=coarse,mixed_x_to_D_given_C=mixed_x_to_D,mixed_C_to_y_given_D=mixed_C_to_y,within_fixed_classes=within,residual=total-coarse,chain_sum=math.fsum([coarse,mixed_x_to_D,mixed_C_to_y,within]))

def word_order_signatures(words):
    if not words or any(not isinstance(w,str) or not w for w in words):raise ValueError('Nonempty literal words required')
    pairs=Counter((a[-1],b[0]) for a,b in zip(words,words[1:]));events=[(a,b,n) for (a,b),n in pairs.items()]
    return dict(word_multiset=dict(sorted(Counter(words).items())),symbol_counts=dict(sorted(Counter(''.join(words)).items())),initial_counts=dict(sorted(Counter(w[0] for w in words).items())),final_counts=dict(sorted(Counter(w[-1] for w in words).items())),within_bigrams=[[a,b,n] for (a,b),n in sorted(Counter(p for w in words for p in zip(w,w[1:])).items())],boundary_pairs=[[a,b,n] for (a,b),n in sorted(pairs.items())],boundary_mi=_information(events,lambda a,b:a,lambda a,b:b) if events else 0.0)
