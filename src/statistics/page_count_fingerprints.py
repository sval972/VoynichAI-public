"""Recover small homophone sets using page totals and permutation-invariant line moments."""
from collections import Counter, defaultdict
from itertools import combinations, islice
import numpy as np


def group_counts(rows, parity, cutoff):
    train=[r for r in rows if r[0]%2==parity]
    freq=sum((x for _,x,_ in train),Counter())
    codes=sorted(c for c,n in freq.items() if n>=cutoff)
    letters=sorted({l for _,_,y in train for l in y})
    groups=[]
    for p in sorted({p for p,_,_ in train}):
        selected=[(x,y) for n,x,y in train if n==p]
        x=np.array([[a[c] for c in codes] for a,_ in selected],dtype=np.int64)
        y=np.array([[b[l] for l in letters] for _,b in selected],dtype=np.int64)
        groups.append((p,x,y))
    return codes,letters,groups


def rotate_equal_sizes(groups):
    sizes=defaultdict(list)
    for i,(_,x,_) in enumerate(groups):
        sizes[len(x)].append(i)
    order=list(range(len(groups)))
    for group in sizes.values():
        for i,j in zip(group,group[1:]+group[:1]):
            order[i]=j
    return order


def features(groups,candidates,audit,stats):
    # candidates use a zero-filled dummy column to represent shorter sets.
    a,b,c=candidates.T
    totals=[]
    pairs=[]
    for (_,x,_),(first,selfpairs,cross) in zip(groups,stats):
        if audit:
            counts=x[:,a]+x[:,b]+x[:,c]
            totals.append(counts.sum(axis=0))
            pairs.append((counts*(counts-1)//2).sum(axis=0))
        else:
            totals.append(first[a]+first[b]+first[c])
            pairs.append(selfpairs[a]+selfpairs[b]+selfpairs[c]+cross[a,b]+cross[a,c]+cross[b,c])
    return np.array(totals).T,np.array(pairs).T


def fit(rows,parity,audit=False,cutoff=10,width=3):
    codes,letters,groups=group_counts(rows,parity,cutoff)
    dummy=len(codes)
    groups=[(p,np.pad(x,((0,0),(0,1))),y) for p,x,y in groups]
    stats=[(x.sum(axis=0),(x*(x-1)//2).sum(axis=0),x.T@x) for _,x,y in groups]
    actual_first=np.array([y.sum(axis=0) for _,x,y in groups])
    actual_pairs=np.array([(y*(y-1)//2).sum(axis=0) for _,x,y in groups])
    wrong=rotate_equal_sizes(groups)
    conditions=("TOTAL","MOMENTS","WRONG_TOTAL","WRONG_MOMENTS")
    outcomes={cond:{} for cond in conditions}
    examined=0
    for n in range(width+1):
        subsets=combinations(range(dummy),n)
        while batch:=list(islice(subsets,256)):
            indices=np.array([s+(dummy,)*(3-len(s)) for s in batch],dtype=int)
            totals,pairs=features(groups,indices,audit,stats)
            examined+=len(batch)
            for shifted,order in ((False,range(len(groups))),(True,wrong)):
                prefix="WRONG_" if shifted else ""
                for j,letter in enumerate(letters):
                    first=actual_first[order,j]
                    second=actual_pairs[order,j]
                    e1=np.abs(totals-first).sum(axis=1)
                    e2=np.abs(pairs-second).sum(axis=1)
                    # Integer equivalent to equal weighting of relative L1 errors with +1 denominators.
                    for suffix,loss in (("TOTAL",e1),("MOMENTS",e1*(1+second.sum())+e2*(1+first.sum()))):
                        board=outcomes[prefix+suffix]
                        best=int(loss.min())
                        old=board.get(letter)
                        if old and best>old["loss"]:
                            continue
                        ties=[set(codes[k] for k in batch[i]) for i in np.flatnonzero(loss==best)]
                        if not old or best<old["loss"]:
                            board[letter]=dict(loss=best,ties=len(ties),possible=set.union(*ties),
                                               required=set.intersection(*ties))
                        else:
                            old["ties"]+=len(ties)
                            old["possible"].update(set.union(*ties))
                            old["required"].intersection_update(set.intersection(*ties))
    fitted={}
    for cond,board in outcomes.items():
        mapping={}
        for c in codes:
            possible=[l for l,b in board.items() if c in b["possible"]]
            mapping[c]=possible[0] if len(possible)==1 and c in board[possible[0]]["required"] else ""
        scored={l:{"loss":v["loss"],"ties":v["ties"],"possible":sorted(v["possible"]),
                   "required":sorted(v["required"])} for l,v in board.items()}
        fitted[cond]=dict(mapping=mapping,letter_sets=scored)
    return fitted,dict(pages=[p for p,_,_ in groups],codes=len(codes),sets=examined,
                       moved_pages=sum(i!=j for i,j in enumerate(wrong)))
