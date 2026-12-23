"""Conditional capacity of complete donor lines versus pooled visible words."""
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from random import Random
import re
import numpy as np
from src.statistics.adjacent_line_inheritance import unrestricted
from src.statistics.expansion_endpoint_codes import assignment
from src.statistics.unbounded_component_inheritance import shared


def calculate(donors,targets,compatible,audit,rng,draws):
    n=len(donors)
    assert n==len(targets) and n>=2
    matrix=[[0]*n for _ in range(n)]
    pooled=0
    for j,target in enumerate(targets):
        m=len(target)
        pool=[]
        for i,donor in enumerate(donors):
            masks=[sum(1<<q for q,y in enumerate(target) if compatible(x,y)) for x in donor]
            matrix[i][j]=unrestricted([*masks,(1<<m)-1],m,audit)
            pool.extend(masks)
        pooled+=unrestricted(pool,m,audit)
    weights={i:dict(enumerate(row)) for i,row in enumerate(matrix)}
    mapping,cert=assignment(weights)
    bank=sum(weights[i][j] for i,j in mapping.items())
    assert cert["dual"]==cert["cost"] and len(mapping)==n
    bysize=defaultdict(list)
    for i,d in enumerate(donors):bysize[len(d)].append(i)
    null=[0]*draws
    expected=Fraction()
    movable=0
    for indices in bysize.values():
        cells=[[matrix[i][j] for i in indices] for j in indices]
        expected+=Fraction(sum(map(sum,cells)),len(indices))
        movable+=sum(len(set(c))>1 for c in cells)
        if audit and len(indices)<=6:
            totals=[sum(matrix[i][j] for i,j in zip(perm,indices)) for perm in permutations(indices)]
            assert Fraction(sum(totals),len(totals))==Fraction(sum(map(sum,cells)),len(indices))
        for k in range(draws):
            order=indices.copy()
            rng.shuffle(order)
            null[k]+=sum(matrix[i][j] for i,j in zip(order,indices))
    return dict(matrix=matrix,donor_lengths=list(map(len,donors)),target_lengths=list(map(len,targets)),
                PRED=sum(matrix[i][i] for i in range(n)),BANK1=bank,
                BANKR=sum(map(max,zip(*matrix))),POOL=pooled,expected=str(expected),
                possible_change=movable,null=null)


def evaluate(books,views,audit,seed,draws=511):
    pages=defaultdict(dict)
    for k in sorted(set.intersection(*(set(books[v]) for v in views))):
        g,p,line=k
        match=re.fullmatch(re.escape(p)+r"\.([0-9]+)",line)
        if not match:continue
        words=[books[v][k] for v in views]
        lengths=set(map(len,words))
        if len(lengths)==1 and min(lengths)>=4:
            n=int(match[1])
            assert n not in pages[g,p]
            pages[g,p][n]=list(zip(*words,strict=True))
    rng=Random(seed)
    @lru_cache(maxsize=100000)
    def compatible(x,y):
        return any(shared(a,b,audit)==min(len(a),len(b)) for a,b in zip(x,y))
    evidence=defaultdict(dict)
    for (g,p),lines in sorted(pages.items()):
        ids=[n for n in sorted(lines) if n%2 and n+1 in lines]
        if len(ids)<2:continue
        row=calculate([lines[n] for n in ids],[lines[n+1] for n in ids],compatible,audit,rng,draws)
        row["odd_numbers"]=ids
        evidence[g][p]=row
    summary=dict(groups=len(evidence),pages=sum(map(len,evidence.values())),methods={})
    if not evidence:return summary,evidence
    ns=[]
    values=defaultdict(list)
    references=[]
    mutable=0
    active=0
    lines=0
    for group in evidence.values():
        work=list(group.values())
        n=sum(sum(r["target_lengths"]) for r in work)
        ns.append(n)
        for method in ("PRED","BANK1","BANKR","POOL"):
            values[method].append(Fraction(sum(r[method] for r in work),n))
        values["residual"].append(values["PRED"][-1]-sum(Fraction(r["expected"]) for r in work)/n)
        references.append(np.array([r["null"] for r in work]).sum(axis=0)/n)
        count=sum(r["possible_change"] for r in work)
        mutable+=count
        active+=count>0
        lines+=sum(len(r["odd_numbers"]) for r in work)
    enough=len(ns)>=12 and sum(ns)>=150
    for method,group_rates in values.items():
        total=sum(group_rates)
        avg=total/len(ns)
        omissions=[avg]+([(total-v)/(len(ns)-1) for v in group_rates] if len(ns)>1 else [])
        summary["methods"][method]=dict(mean=float(avg),min=float(min(omissions)),max=float(max(omissions)))
        if method!="residual":
            summary["methods"][method]["majority"]="SPARSE" if not enough else "EXCLUDED" if max(omissions)<.5 else "PERMITTED" if min(omissions)>=.5 else "MIXED"
    observed=summary["methods"]["PRED"]["mean"]
    p=(1+int((np.mean(references,axis=0)>=observed-1e-12).sum()))/(1+draws)
    summary.update(target_words=sum(ns),target_lines=lines,movable_lines=mutable,movable_groups=active,
                   upper_p=p,preference=active>=8 and mutable>=30 and summary["methods"]["residual"]["min"]>.03 and p<=.025)
    return summary,evidence
