"""One offer, one view, with no access to arms, labels or answers."""
from collections import Counter
from itertools import combinations
from math import log, isfinite
import numpy as np
import core

VIEWS = ("IT","ZL")
CUT = log(20)


def geometry(layout):
    assert [(r[2],r[3]) for r in layout["grade"]] == [(25,25),(28,28),(46,45),(22,22),(23,24)]
    result = {}
    for i,v in enumerate(VIEWS):
        fit = [r[2] for r in layout["fitting"][v]]
        adm = [r[2+i] for r in layout["admission"]]
        grade = [r[2+i] for r in layout["grade"]]
        assert (len(fit),sum(fit),len(adm),sum(adm))==(17+i,480,6,144)
        assert min(fit+adm+grade)>=3
        result[v]=(fit,adm,grade)
    return result


def lines(raw,view):
    assert len(raw)==144 and view in VIEWS
    parts=core.fragment(raw,[25,28,45,22,24])
    if view=="IT":
        parts[2]=np.append(parts[2],parts[2][-1])
        parts[4]=parts[4][:-1]
    return [x.tolist() for x in parts]


def controller(pair_views):
    counts = [Counter(h for line in pair_views[v] for h in line[2:]) for v in VIEWS]
    assert all(c.total()==134 for c in counts)
    return [[x,y] for x,y in combinations(range(26),2) if all(c[x]+c[y]>=29 for c in counts)]


def score(lines,bank,ref,grade):
    value,n=core.likelihood(lines,bank,ref["model"],grade)
    if value is None or not isfinite(value):
        raise ValueError("incomplete likelihood")
    return value,n


def fit(prefix,widths,refs):
    order=list(core.registry(prefix,range(26)))
    encoded=core.mirror(prefix,order)
    chunks=core.fragment(encoded,widths)
    banks={m:core.fitted(chunks,r) for m,r in refs.items()}
    return dict(order=order,banks=banks)


def admit(first,menu,widths,locked,refs):
    banks=locked["banks"]
    chunks=core.fragment(core.mirror(first,locked["order"]),widths)
    assert core.events(chunks).shape==(3,132)
    scores,counts={},{}
    for m,r in refs.items():
        total,counts[m]=score(chunks,banks[m],r,False)
        scores[m]=total/132
    best=max(banks[m]["best"] for m in menu)
    top=[m for m in menu if banks[m]["best"]==best]
    candidate=top[0]
    ok=(len(top)==1 and scores[candidate]>=refs[candidate]["floor"] and
        all(scores[candidate]-scores[m]>.05 for m in menu if m!=candidate))
    return dict(call=candidate if ok else None,leaders=top,scores=scores,counts=counts,
                floors={m:r["floor"] for m,r in refs.items()})


def baseline(prefix,widths,raw,locked,call,refs):
    assert sum(map(len,raw))==144
    if call is None:
        return dict(predictions=[None]*144,base=False)
    order=locked["order"]
    banks=locked["banks"]
    predictions=core.read_ordered([x for line in raw for x in line],order[:len(set(prefix))],banks[call],True)
    chunks=[core.mirror(s,order) for s in raw]
    donor=core.fragment(core.mirror(prefix,order),widths)
    _,u,t=core.law(donor)
    ev=core.events(chunks)
    assert ev.shape==(3,134)
    vals,counts={},{}
    for m,r in refs.items():
        vals[m],counts[m]=score(chunks,banks[m],r,True)
    rivals=[float(sum(core.copy_scores(donor,chunks))),float(np.log(t[tuple(ev)]).sum()),
            float(np.log(u[ev[2]]).sum()),vals["F" if call=="L" else "L"]]
    margins=[vals[call]-v for v in rivals]
    assert all(map(isfinite,margins))
    return dict(predictions=predictions,base=min(margins)>=CUT,model=vals[call],
                rivals=rivals,margins=margins,counts=counts)


def batch(pairs,raw,locked,call,refs):
    assert 1<=len(pairs)<=8 and call in refs
    scores=[]
    for a,b in pairs:
        swap={a:b,b:a}
        transformed=[core.mirror([swap.get(x,x) for x in line],locked["order"]) for line in raw]
        value,count=score(transformed,locked["banks"][call],refs[call],True)
        scores.append([a,b,value,count])
    return scores


def decide(admissions,baselines,pairs,rows):
    out={}
    for v in VIEWS:
        call=admissions[v]["call"]
        base=baselines[v]
        assert [r[:2] for r in rows[v]]==(pairs if call else [])
        gaps=[base["model"]-row[2] for row in rows[v]]
        out[v]=dict(call=call,base=base["base"],minimum=min(gaps,default=None),
                    certificate=bool(base["base"] and gaps and min(gaps)>=CUT))
    admitted=out["IT"]["call"] is not None and out["IT"]["call"]==out["ZL"]["call"]
    return dict(views=out,admitted=admitted,pairs=len(pairs),
                base=admitted and all(d["base"] for d in out.values()),
                certificate=admitted and all(d["certificate"] for d in out.values()))

