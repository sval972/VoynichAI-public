"""Unlabelled incidence of word types shared among six recorded lines."""
from collections import Counter,defaultdict
from itertools import combinations, permutations
import re
import numpy as np

PERMS=tuple(permutations(range(6)))
TABLE=np.array([[sum(1<<p[i] for i in range(6) if mask & (1<<i)) for mask in range(64)]
                for p in PERMS],dtype=np.uint8)
IDENTITY=tuple(range(6))


def signature(lines,audit):
    masks=defaultdict(int)
    for i,line in enumerate(lines):
        for word in set(line):
            masks[word] |= 1<<i
    raw=tuple(sorted(m for m in masks.values() if m.bit_count()>=2))
    if audit:
        sets=[set(line) for line in lines]
        other=Counter(sum(1<<j for j,s in enumerate(sets) if w in s) for w in set.union(*sets))
        assert Counter(raw)==Counter({m:n for m,n in other.items() if m.bit_count()>=2})
    if raw:
        matrix=np.sort(TABLE[:,raw],axis=1)
        canon=min(map(bytes,matrix))
        same=np.flatnonzero(np.all(matrix==np.array(raw),axis=1))
    else:
        canon=b""
        same=range(len(PERMS))
    fixed=sum(all(PERMS[j][i]==i for j in same) for i in range(6))
    degree=tuple(sorted(sum(bool(m&(1<<i)) for m in raw) for i in range(6)))
    sizes=tuple(sorted(m.bit_count() for m in raw))
    return dict(raw=raw,canon=canon,coarse=(degree,sizes),fixed=fixed,autos=len(same),
                informative=fixed>=4 and len(raw)>=3)


def maps(left,right,audit):
    if left["canon"]!=right["canon"]:return set()
    x,y=left["raw"],right["raw"]
    if x:
        matrix=np.sort(TABLE[:,x],axis=1)
        found=set(np.flatnonzero(np.all(matrix==np.array(y),axis=1)).tolist())
    else:
        found=set(range(len(PERMS)))
    if audit:
        def members(m):
            return tuple(i for i in range(6) if (1<<i)&m)
        a,b=[list(map(members,v)) for v in (x,y)]
        test=set()
        for j,p in enumerate(PERMS):
            if sorted(tuple(sorted(p[i] for i in subset)) for subset in a)==sorted(b):
                test.add(j)
        assert test==found
    assert len(found)==left["autos"]==right["autos"]
    return found


def blocks(source,target):
    pages=defaultdict(dict)
    for k in sorted(source.keys()&target.keys()):
        g,p,line=k
        m=re.fullmatch(re.escape(p)+r"\.([0-9]+)",line)
        if m:
            n=int(m[1])
            assert n not in pages[g,p]
            pages[g,p][n]=k
    out=[]
    tails=0
    for page,d in sorted(pages.items()):
        order=sorted(d)
        tails+=len(order)%6
        for start in range(0,len(order)-5,6):
            ns=order[start:start+6]
            out.append([d[i] for i in ns])
    return out,tails


def evaluate(source,target,audit):
    roster,tails=blocks(source,target)
    names=[row[0][0] for row in roster]
    left,right=([signature([book[k] for k in row],audit) for row in roster] for book in (source,target))
    exact,coarse=defaultdict(list),defaultdict(list)
    for i,r in enumerate(right):
        exact[r["canon"]].append(i)
        coarse[r["coarse"]].append(i)
    records=[]
    for i,r in enumerate(left):
        if not r["informative"]:continue
        hits=exact[r["canon"]]
        same=i in hits
        orders=maps(r,right[i],audit) if same else set()
        restored=min((sum(k==v for k,v in enumerate(PERMS[h])) for h in orders),default=0)
        actual=0 in orders
        good=hits==[i]
        records.append(dict(index=i,group=names[i],hits=hits[:],coarse=len(coarse[r["coarse"]]),true=same,
                            compatible=actual,unique=len(hits)==1,correct=good,
                            guaranteed=restored,correct_four=bool(good and restored>=4)))
    def rates(rows):
        calls=sum(r["unique"] for r in rows)
        correct=sum(r["correct"] for r in rows)
        return [correct/calls if calls else 0,sum(r["correct_four"] for r in rows)/len(rows) if rows else 0]
    groups=sorted({r["group"] for r in records})
    ppv,recognition=rates(records)
    allrates=[rates([r for r in records if r["group"]!=g]) for g in groups]+[[ppv,recognition]]
    weakest=list(map(min,zip(*allrates)))
    stats=dict(blocks=len(roster),discarded_tail_lines=tails,groups=len(groups),queries=len(records),
               all_true_canon=sum(a["canon"]==b["canon"] for a,b in zip(left,right)),
               true_canon=sum(r["true"] for r in records),true_assignment=sum(r["compatible"] for r in records),
               unique=sum(r["unique"] for r in records),correct=sum(r["correct"] for r in records),
               correct_four=sum(r["correct_four"] for r in records),ppv=ppv,recognition=recognition,
               ambiguous=sum(len(r["hits"])>1 for r in records),absent=sum(not r["hits"] for r in records),
               false_after_removal=sum(bool(set(r["hits"])-{r["index"]}) for r in records),
               coarse_candidates=sum(r["coarse"] for r in records),exact_candidates=sum(len(r["hits"]) for r in records),
               omission_min=weakest,passes=len(records)>=20 and len(groups)>=8 and weakest[0]>=.9 and weakest[1]>.5)
    matches=[]
    counts=Counter()
    for i,j in combinations(range(len(roster)),2):
        if names[i]==names[j]:continue
        both=[]
        eligible=[]
        for label,rows in (("source",left),("target",right)):
            a,b=rows[i],rows[j]
            can=a["informative"] and b["informative"]
            eligible.append(can)
            counts[label+"_opportunities"]+=can
            idx=maps(a,b,audit) if can and a["canon"]==b["canon"] else set()
            both.append(idx)
            counts[label+"_matches"]+=bool(idx)
        counts["joint_opportunities"]+=all(eligible)
        counts["joint_matches"]+=bool(both[0]&both[1])
        if any(both):
            matches.append([i,j,*[sorted(s) for s in both],sorted(both[0]&both[1])])
    stats["cross_group"]=dict(counts)
    return stats,dict(roster=roster,queries=records,cross_group=matches,
                      signatures=[[dict(raw=r["raw"],autos=r["autos"],fixed=r["fixed"]) for r in panel] for panel in (left,right)])
